"""Entrada principal da CecilIA (MVP local com arquitetura plugavel)."""

from __future__ import annotations

import argparse
import logging
from datetime import date, datetime, timedelta
from typing import Any

from bot.comandos import COMANDOS_SUPORTADOS, processar_comando
from bot.formatador import formatar_mensagem_erro
from bot.notificacoes import GerenciadorNotificacoes
from channels import criar_canal_saida
from config import (
    BANCO_DADOS_PATH,
    CANAL_SAIDA,
    DESTINATARIOS_EXTRA,
    DESTINATARIOS_GRUPOS,
    DESTINATARIO_PADRAO,
    ENVIAR_ALERTAS_AGENDADOS,
    EXPORT_DIR,
    FONTE_DADOS,
    HORARIOS_AGENDADOS,
    LOG_BACKUP_COUNT,
    LOG_DIR,
    LOG_JSON,
    LOG_LEVEL,
    LOG_MAX_BYTES,
    SIMULAR_ENVIO,
    modo_scheduler_ativo,
    validar_configuracao,
)
from core.comparador import detectar_mudancas_grade
from core.filtros import filtrar_aulas_do_dia
from core.logging_utils import configurar_logging
from core.templates import template_alteracao_detectada, template_conflito_grade
from core.validacao import detectar_conflitos_grade
from database.controle_envio import ControleEnvio
from database.repositorio import RepositorioAcademico
from scheduler.tarefas import executar_tarefas_agendadas
from sources import ContextoAcademico, criar_fonte_dados
from scraper.grade import coletar_grade_simulada


def _imprimir_seguro(texto: str) -> None:
    try:
        print(texto)
    except UnicodeEncodeError:
        print((texto or "").encode("cp1252", errors="replace").decode("cp1252"))


def _fechar_recurso(recurso: Any) -> None:
    fechar = getattr(recurso, "fechar", None)
    if callable(fechar):
        try:
            fechar()
        except Exception as erro:  # noqa: BLE001
            logging.warning("Falha ao fechar recurso: %s", erro)


def _resolver_destinatarios(destino_cli: str) -> list[str]:
    """Monta lista final de destinos, com deduplicacao preservando ordem."""
    destino_unico = (destino_cli or "").strip()
    if destino_unico:
        return [destino_unico]

    base = DESTINATARIO_PADRAO or "aluno_teste"
    candidatos = [base, *DESTINATARIOS_EXTRA, *DESTINATARIOS_GRUPOS]

    destinos: list[str] = []
    vistos: set[str] = set()
    for item in candidatos:
        valor = (item or "").strip()
        if not valor:
            continue
        chave = valor.casefold()
        if chave in vistos:
            continue
        vistos.add(chave)
        destinos.append(valor)

    return destinos or ["aluno_teste"]


def _chave_duplicidade(comando: str, data_referencia: date) -> tuple[str, bool]:
    data_iso = data_referencia.strftime("%Y-%m-%d")
    cmd = (comando or "").strip().lower()

    if cmd == "/hoje":
        return f"resumo_dia:{data_iso}", True
    if cmd == "/amanha":
        return f"resumo_amanha:{(data_referencia + timedelta(days=1)).strftime('%Y-%m-%d')}", True
    if cmd == "/semana":
        return f"resumo_semana:{data_iso}", True
    if cmd == "/proxima":
        return f"proxima_aula:{data_iso}", True
    if cmd == "/provas":
        return f"provas:{data_iso}", True
    if cmd == "/ajuda":
        return f"ajuda:{data_iso}", False
    return f"comando:{cmd or 'vazio'}:{data_iso}", False


def _publicar_mensagem(
    notificador: GerenciadorNotificacoes,
    destinatarios: list[str],
    chave: str,
    mensagem: str,
    controlar_duplicidade: bool,
) -> dict[str, Any]:
    # Para WhatsApp Web, SIMULAR_ENVIO=true nao dispara envio real.
    if SIMULAR_ENVIO and getattr(notificador.canal, "nome", "") == "whatsapp_web":
        resultados: dict[str, dict[str, Any]] = {}
        for destino in destinatarios:
            _imprimir_seguro("\n================ PREVIEW (SIMULACAO) ================")
            _imprimir_seguro(f"Destino: {destino}")
            _imprimir_seguro("------------------------------------------------------")
            _imprimir_seguro(mensagem)
            _imprimir_seguro("======================================================\n")
            resultados[destino] = {"enviado": False, "motivo": "simulado", "destinatario": destino}

        return {
            "enviado": False,
            "simulado": True,
            "total_destinos": len(destinatarios),
            "enviados": 0,
            "falhas": 0,
            "resultados": resultados,
        }

    resultados: dict[str, dict[str, Any]] = {}
    total_enviados = 0
    total_falhas = 0

    for destinatario in destinatarios:
        if controlar_duplicidade:
            resultado = notificador.enviar_com_controle(
                destinatario=destinatario,
                chave=chave,
                mensagem=mensagem,
            )
        else:
            resultado = notificador.enviar_sem_controle(
                destinatario=destinatario, mensagem=mensagem
            )

        resultados[destinatario] = resultado
        if bool(resultado.get("enviado")):
            total_enviados += 1
        else:
            total_falhas += 1

    return {
        "enviado": total_enviados > 0,
        "total_destinos": len(destinatarios),
        "enviados": total_enviados,
        "falhas": total_falhas,
        "resultados": resultados,
    }


def _logar_filtros(comando: str, contexto: ContextoAcademico) -> None:
    cmd = (comando or "").strip().lower()
    if cmd == "/hoje":
        qtd = len(filtrar_aulas_do_dia(contexto.aulas, contexto.data_referencia))
        logging.info("Filtro /hoje aplicado | aulas=%s", qtd)
    elif cmd == "/amanha":
        qtd = len(
            filtrar_aulas_do_dia(contexto.aulas, contexto.data_referencia + timedelta(days=1))
        )
        logging.info("Filtro /amanha aplicado | aulas=%s", qtd)
    elif cmd == "/semana":
        logging.info("Filtro /semana aplicado | aulas_totais=%s", len(contexto.aulas))
    elif cmd == "/provas":
        logging.info("Filtro /provas aplicado | provas=%s", len(contexto.provas))


def _alertas_contexto(
    repo: RepositorioAcademico,
    notificador: GerenciadorNotificacoes,
    destinatarios: list[str],
    contexto: ContextoAcademico,
    versao_mock: str,
    tipo_fonte: str,
) -> None:
    grade_anterior = repo.carregar_grade()
    if not grade_anterior and tipo_fonte == "mock":
        grade_anterior = coletar_grade_simulada(contexto.data_referencia, versao="anterior")
        if versao_mock == "anterior":
            grade_anterior = []

    mudancas = detectar_mudancas_grade(grade_anterior, contexto.aulas)
    conflitos = detectar_conflitos_grade(contexto.aulas)

    logging.info(
        "Analise de mudancas | novas=%s removidas=%s sala=%s horario=%s",
        len(mudancas.get("novas_aulas", [])),
        len(mudancas.get("aulas_removidas", [])),
        len(mudancas.get("alteracoes_sala", [])),
        len(mudancas.get("alteracoes_horario", [])),
    )
    logging.info("Analise de conflitos | total=%s", len(conflitos))

    data_iso = contexto.data_referencia.strftime("%Y-%m-%d")
    if any(
        [
            mudancas.get("novas_aulas"),
            mudancas.get("aulas_removidas"),
            mudancas.get("alteracoes_sala"),
            mudancas.get("alteracoes_horario"),
        ]
    ):
        resultado = _publicar_mensagem(
            notificador=notificador,
            destinatarios=destinatarios,
            chave=f"alteracoes:{data_iso}",
            mensagem=template_alteracao_detectada(mudancas),
            controlar_duplicidade=True,
        )
        logging.info("Alerta de alteracoes | status=%s", resultado)

    if conflitos:
        resultado = _publicar_mensagem(
            notificador=notificador,
            destinatarios=destinatarios,
            chave=f"conflitos:{data_iso}",
            mensagem=template_conflito_grade(conflitos),
            controlar_duplicidade=True,
        )
        logging.info("Alerta de conflito | status=%s", resultado)


def _executar_comando(
    comando: str,
    contexto: ContextoAcademico,
    notificador: GerenciadorNotificacoes,
    destinatarios: list[str],
    repo: RepositorioAcademico,
    horario_atual: str | None = None,
    aplicar_controle_duplicidade: bool = False,
) -> None:
    cmd = (comando or "").strip().lower()
    _logar_filtros(cmd, contexto)

    mensagem = processar_comando(
        comando=cmd,
        contexto=contexto.para_dict(),
        horario_atual=horario_atual,
    )
    chave, controlar_duplicidade = _chave_duplicidade(cmd, contexto.data_referencia)
    controlar_duplicidade = controlar_duplicidade and aplicar_controle_duplicidade

    resultado = _publicar_mensagem(
        notificador=notificador,
        destinatarios=destinatarios,
        chave=chave,
        mensagem=mensagem,
        controlar_duplicidade=controlar_duplicidade,
    )
    logging.info("Resposta enviada | comando=%s status=%s", cmd, resultado)

    repo.registrar_execucao(
        {
            "comando": cmd,
            "data_referencia": contexto.data_referencia.strftime("%d/%m/%Y"),
            "total_aulas": len(contexto.aulas),
            "total_provas": len(contexto.provas),
            "total_avisos": len(contexto.avisos),
        }
    )


def _loop_interativo(
    contexto: ContextoAcademico,
    notificador: GerenciadorNotificacoes,
    destinatarios: list[str],
    repo: RepositorioAcademico,
) -> int:
    _imprimir_seguro("\n📚 CecilIA iniciada em modo local.")
    _imprimir_seguro("Comandos: /hoje /amanha /semana /proxima /provas /ajuda")
    _imprimir_seguro("Para sair, use: /sair\n")

    while True:
        try:
            comando = input("Comando CecilIA > ").strip()
        except (EOFError, KeyboardInterrupt):
            _imprimir_seguro("\n✅ Sessao encerrada.")
            return 0

        if not comando:
            continue
        if comando.lower() in {"/sair", "sair", "exit", "quit"}:
            _imprimir_seguro("✅ Sessao encerrada.")
            return 0
        try:
            _executar_comando(comando, contexto, notificador, destinatarios, repo)
        except Exception as erro:  # noqa: BLE001
            logging.exception("Falha ao processar comando | comando=%s erro=%s", comando, erro)
            _publicar_mensagem(
                notificador=notificador,
                destinatarios=destinatarios,
                chave=f"erro:{datetime.now().strftime('%Y-%m-%d')}",
                mensagem=formatar_mensagem_erro(),
                controlar_duplicidade=True,
            )


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CecilIA - Assistente academica local")
    parser.add_argument("--destinatario", type=str, default="", help="Destino simulado")
    parser.add_argument(
        "--versao-mock",
        type=str,
        default="atual",
        choices=["atual", "anterior"],
        help="Cenario de mock",
    )

    parser.add_argument(
        "--comando", type=str, default="", help="Compatibilidade: executa comando unico"
    )
    parser.add_argument("--hora-atual", type=str, default="", help="Horario para /proxima (HH:MM)")

    subparsers = parser.add_subparsers(dest="submodo")
    parser_comando = subparsers.add_parser("comando", help="Executa um comando e encerra")
    parser_comando.add_argument("valor", type=str, help="Comando (/hoje, /semana...)")
    parser_comando.add_argument("--hora-atual", type=str, default="", help="Horario para /proxima")

    subparsers.add_parser("interativo", help="Inicia modo interativo (padrao)")
    subparsers.add_parser("listar-comandos", help="Lista comandos disponiveis")

    return parser.parse_args()


def _resolver_comando_cli(args: argparse.Namespace) -> tuple[str | None, str | None]:
    if args.submodo == "listar-comandos":
        return "listar-comandos", None
    if args.submodo == "comando":
        return (args.valor or "").strip(), (args.hora_atual or "").strip() or None
    if (args.comando or "").strip():
        return (args.comando or "").strip(), (args.hora_atual or "").strip() or None
    return None, None


def _carregar_contexto(
    fonte,
    data_ref: date,
    versao_mock: str,
    repo: RepositorioAcademico,
    controle: ControleEnvio,
    notificador: GerenciadorNotificacoes,
    destinatarios: list[str],
    enviar_alertas: bool = True,
) -> ContextoAcademico:
    contexto = fonte.carregar_contexto(data_ref, versao_mock=versao_mock)

    logging.info(
        "Contexto carregado | aulas=%s provas=%s avisos=%s export_dir=%s",
        len(contexto.aulas),
        len(contexto.provas),
        len(contexto.avisos),
        EXPORT_DIR,
    )

    if enviar_alertas:
        _alertas_contexto(
            repo=repo,
            notificador=notificador,
            destinatarios=destinatarios,
            contexto=contexto,
            versao_mock=versao_mock,
            tipo_fonte=fonte.nome,
        )

    repo.salvar_grade(contexto.aulas)
    repo.salvar_provas(contexto.provas)
    repo.salvar_avisos(contexto.avisos)
    controle.limpar_registros_antigos()
    return contexto


def main() -> int:
    args = _parse_args()
    configurar_logging(
        pasta_logs=LOG_DIR,
        nivel=LOG_LEVEL,
        usar_json=LOG_JSON,
        max_bytes=LOG_MAX_BYTES,
        backups=LOG_BACKUP_COUNT,
    )

    try:
        validar_configuracao()
    except Exception as erro:  # noqa: BLE001
        logging.exception("Configuracao invalida | erro=%s", erro)
        return 1

    destinatarios = _resolver_destinatarios(args.destinatario)
    versao_mock = (args.versao_mock or "atual").strip().lower()
    comando_unico, hora_atual = _resolver_comando_cli(args)
    forcar_interativo = args.submodo == "interativo"

    if comando_unico == "listar-comandos":
        _imprimir_seguro(
            "Comandos disponiveis: " + ", ".join(sorted(COMANDOS_SUPORTADOS)) + ", /sair"
        )
        return 0

    fonte = criar_fonte_dados(FONTE_DADOS)
    canal = criar_canal_saida(CANAL_SAIDA)
    repo = RepositorioAcademico(caminho_banco=BANCO_DADOS_PATH)
    controle = ControleEnvio(caminho_banco=BANCO_DADOS_PATH)
    notificador = GerenciadorNotificacoes(canal=canal, controle_envio=controle)

    try:
        logging.info(
            "Inicializando CecilIA | fonte=%s canal=%s simular_envio=%s destinos=%s",
            fonte.nome,
            canal.nome,
            SIMULAR_ENVIO,
            ", ".join(destinatarios),
        )

        if modo_scheduler_ativo() and not comando_unico and not forcar_interativo:
            logging.info("Modo scheduler ativo. Horarios: %s", ", ".join(HORARIOS_AGENDADOS))

            def _callback_scheduler() -> int:
                try:
                    data_ref = datetime.now().date()
                    contexto_local = _carregar_contexto(
                        fonte=fonte,
                        data_ref=data_ref,
                        versao_mock=versao_mock,
                        repo=repo,
                        controle=controle,
                        notificador=notificador,
                        destinatarios=destinatarios,
                        enviar_alertas=ENVIAR_ALERTAS_AGENDADOS,
                    )
                    _executar_comando(
                        comando="/hoje",
                        contexto=contexto_local,
                        notificador=notificador,
                        destinatarios=destinatarios,
                        repo=repo,
                        aplicar_controle_duplicidade=True,
                    )
                    return 0
                except Exception as erro:  # noqa: BLE001
                    logging.exception("Falha na execucao agendada | erro=%s", erro)
                    _publicar_mensagem(
                        notificador=notificador,
                        destinatarios=destinatarios,
                        chave=f"erro:{datetime.now().strftime('%Y-%m-%d')}",
                        mensagem=formatar_mensagem_erro(),
                        controlar_duplicidade=True,
                    )
                    return 1

            executar_tarefas_agendadas(_callback_scheduler, HORARIOS_AGENDADOS)
            return 0

        data_ref = datetime.now().date()
        contexto = _carregar_contexto(
            fonte=fonte,
            data_ref=data_ref,
            versao_mock=versao_mock,
            repo=repo,
            controle=controle,
            notificador=notificador,
            destinatarios=destinatarios,
            enviar_alertas=not bool(comando_unico),
        )

        if comando_unico:
            _executar_comando(
                comando=comando_unico,
                contexto=contexto,
                notificador=notificador,
                destinatarios=destinatarios,
                repo=repo,
                horario_atual=hora_atual,
            )
            return 0

        return _loop_interativo(contexto, notificador, destinatarios, repo)
    finally:
        _fechar_recurso(canal)


if __name__ == "__main__":
    raise SystemExit(main())
