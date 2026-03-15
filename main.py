"""Entrada principal da CecilIA em modo local/simulado."""

from __future__ import annotations

import argparse
import logging
from datetime import date, datetime, timedelta
from pathlib import Path

from bot.comandos import COMANDOS_SUPORTADOS, processar_comando
from bot.formatador import formatar_mensagem_erro
from bot.notificacoes import GerenciadorNotificacoes
from bot.whatsapp import enviar_mensagem
from config import DESTINATARIO_PADRAO, LOG_DIR, MODO_SIMULADO, SIMULAR_ENVIO, validar_configuracao
from core.comparador import detectar_mudancas_grade
from core.filtros import filtrar_aulas_do_dia
from core.templates import template_alteracao_detectada, template_conflito_grade
from core.validacao import detectar_conflitos_grade
from database.repositorio import RepositorioAcademico
from scraper.avisos import coletar_avisos, coletar_avisos_simulados
from scraper.driver import criar_driver
from scraper.grade import coletar_grade, coletar_grade_simulada
from scraper.login import fazer_login
from scraper.mock_data import carregar_contexto_simulado
from scraper.provas import coletar_provas, coletar_provas_simuladas


def _imprimir_seguro(texto: str) -> None:
    """Imprime texto com fallback para terminais sem suporte a unicode."""
    try:
        print(texto)
    except UnicodeEncodeError:
        print((texto or "").encode("cp1252", errors="replace").decode("cp1252"))


def configurar_logs() -> None:
    """Configura logs em terminal e arquivo local."""
    Path(LOG_DIR).mkdir(parents=True, exist_ok=True)
    arquivo_log = Path(LOG_DIR) / "cecilia.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.FileHandler(arquivo_log, encoding="utf-8"), logging.StreamHandler()],
    )


def _chave_duplicidade(comando: str, data_referencia: date) -> tuple[str, bool]:
    """Retorna chave e regra de duplicidade para o comando informado."""
    data_iso = data_referencia.strftime("%Y-%m-%d")
    cmd = (comando or "").strip().lower()

    if cmd == "/hoje":
        return f"resumo_dia:{data_iso}", True
    if cmd == "/semana":
        return f"resumo_semana:{data_iso}", False
    if cmd == "/amanha":
        return f"resumo_amanha:{(data_referencia + timedelta(days=1)).strftime('%Y-%m-%d')}", False
    if cmd == "/proxima":
        return f"proxima_aula:{data_iso}", False
    if cmd == "/provas":
        return f"provas:{data_iso}", False
    if cmd == "/ajuda":
        return f"ajuda:{data_iso}", False

    return f"comando:{cmd or 'vazio'}:{data_iso}", False


def _publicar_mensagem(
    notificador: GerenciadorNotificacoes,
    destinatario: str,
    chave: str,
    mensagem: str,
    controlar_duplicidade: bool,
) -> dict[str, str | bool]:
    """Publica mensagem final para o usuario (simulada no terminal)."""
    if not SIMULAR_ENVIO:
        print("\n================ MENSAGEM GERADA ================")
        print(mensagem)
        print("=================================================\n")
        return {"enviado": False, "motivo": "simulacao_desativada"}

    if controlar_duplicidade:
        return notificador.enviar_com_controle(destinatario, chave, mensagem)

    return enviar_mensagem(destinatario, mensagem)


def _carregar_contexto_real(data_referencia: date) -> dict:
    """Carrega contexto real via portal (modo futuro)."""
    driver = criar_driver()
    try:
        fazer_login(driver)
        aulas = coletar_grade(driver, data_referencia)
        provas = coletar_provas(driver)
        avisos = coletar_avisos(driver)
    finally:
        driver.quit()

    return {
        "data_referencia": data_referencia,
        "aulas": aulas,
        "provas": provas,
        "avisos": avisos,
    }


def _carregar_contexto_simulado(data_referencia: date, versao_mock: str) -> dict:
    """Carrega contexto simulado para execucao local."""
    contexto = carregar_contexto_simulado(data_referencia=data_referencia, versao=versao_mock)
    # Mantem funcoes dedicadas de cada modulo para facilitar evolucao modular.
    contexto["aulas"] = coletar_grade_simulada(data_referencia, versao=versao_mock)
    contexto["provas"] = coletar_provas_simuladas(data_referencia)
    contexto["avisos"] = coletar_avisos_simulados(data_referencia)
    return contexto


def carregar_contexto_academico(data_referencia: date, versao_mock: str) -> dict:
    """Escolhe entre carregamento simulado ou real."""
    if MODO_SIMULADO:
        logging.info("Modo simulado ativo. Portal real nao sera acessado.")
        return _carregar_contexto_simulado(data_referencia, versao_mock)

    logging.info("Modo real ativo. Conectando ao portal academico.")
    return _carregar_contexto_real(data_referencia)


def _logar_filtros(comando: str, contexto: dict) -> None:
    """Loga quantidade de eventos por filtro aplicado."""
    data_ref = contexto["data_referencia"]
    aulas = contexto.get("aulas", [])
    cmd = (comando or "").strip().lower()

    if cmd == "/hoje":
        qtd = len(filtrar_aulas_do_dia(aulas, data_ref))
        logging.info("Filtro /hoje aplicado. Aulas encontradas: %s", qtd)
    elif cmd == "/amanha":
        qtd = len(filtrar_aulas_do_dia(aulas, data_ref + timedelta(days=1)))
        logging.info("Filtro /amanha aplicado. Aulas encontradas: %s", qtd)
    elif cmd == "/semana":
        logging.info("Filtro /semana aplicado sobre %s aulas totais.", len(aulas))
    elif cmd == "/provas":
        logging.info(
            "Filtro /provas aplicado. Provas encontradas: %s", len(contexto.get("provas", []))
        )


def _publicar_alertas_contexto(
    repo: RepositorioAcademico,
    notificador: GerenciadorNotificacoes,
    destinatario: str,
    contexto: dict,
    versao_mock: str,
) -> None:
    """Publica alertas de conflito e alteracoes detectadas."""
    data_ref = contexto["data_referencia"]
    aulas_atuais = contexto.get("aulas", [])

    grade_anterior = repo.carregar_grade()
    if not grade_anterior and MODO_SIMULADO:
        grade_anterior = coletar_grade_simulada(data_ref, versao="anterior")
        if versao_mock == "anterior":
            grade_anterior = []

    mudancas = detectar_mudancas_grade(grade_anterior, aulas_atuais)
    conflitos = detectar_conflitos_grade(aulas_atuais)

    logging.info(
        "Analise de mudancas: novas=%s removidas=%s sala=%s horario=%s",
        len(mudancas.get("novas_aulas", [])),
        len(mudancas.get("aulas_removidas", [])),
        len(mudancas.get("alteracoes_sala", [])),
        len(mudancas.get("alteracoes_horario", [])),
    )
    logging.info("Analise de conflitos: %s conflito(s) detectado(s).", len(conflitos))

    if any(
        [
            mudancas.get("novas_aulas"),
            mudancas.get("aulas_removidas"),
            mudancas.get("alteracoes_sala"),
            mudancas.get("alteracoes_horario"),
        ]
    ):
        chave = f"alteracoes:{data_ref.strftime('%Y-%m-%d')}"
        mensagem = template_alteracao_detectada(mudancas)
        resultado = _publicar_mensagem(
            notificador=notificador,
            destinatario=destinatario,
            chave=chave,
            mensagem=mensagem,
            controlar_duplicidade=True,
        )
        logging.info("Alerta de alteracoes enviado: %s", resultado)

    if conflitos:
        chave = f"conflitos:{data_ref.strftime('%Y-%m-%d')}"
        mensagem = template_conflito_grade(conflitos)
        resultado = _publicar_mensagem(
            notificador=notificador,
            destinatario=destinatario,
            chave=chave,
            mensagem=mensagem,
            controlar_duplicidade=True,
        )
        logging.info("Alerta de conflito enviado: %s", resultado)


def _executar_comando(
    comando: str,
    contexto: dict,
    notificador: GerenciadorNotificacoes,
    destinatario: str,
    repo: RepositorioAcademico,
    horario_atual: str | None = None,
) -> None:
    """Processa comando e publica a mensagem final para o usuario."""
    cmd = (comando or "").strip().lower()
    _logar_filtros(cmd, contexto)

    mensagem = processar_comando(
        comando=cmd,
        contexto=contexto,
        horario_atual=horario_atual,
    )
    chave, controlar_duplicidade = _chave_duplicidade(cmd, contexto["data_referencia"])

    resultado = _publicar_mensagem(
        notificador=notificador,
        destinatario=destinatario,
        chave=chave,
        mensagem=mensagem,
        controlar_duplicidade=controlar_duplicidade,
    )
    logging.info("Resposta de comando enviada: comando=%s status=%s", cmd, resultado)

    repo.registrar_execucao(
        {
            "comando": cmd,
            "data_referencia": contexto["data_referencia"].strftime("%d/%m/%Y"),
            "total_aulas": len(contexto.get("aulas", [])),
            "total_provas": len(contexto.get("provas", [])),
            "total_avisos": len(contexto.get("avisos", [])),
        }
    )


def _loop_interativo(
    contexto: dict,
    notificador: GerenciadorNotificacoes,
    destinatario: str,
    repo: RepositorioAcademico,
) -> int:
    """Executa loop interativo de comandos no terminal."""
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
            _executar_comando(comando, contexto, notificador, destinatario, repo)
        except Exception as erro:  # noqa: BLE001
            logging.exception("Falha ao processar comando %s: %s", comando, erro)
            mensagem_erro = formatar_mensagem_erro()
            _publicar_mensagem(
                notificador=notificador,
                destinatario=destinatario,
                chave=f"erro:{datetime.now().strftime('%Y-%m-%d')}",
                mensagem=mensagem_erro,
                controlar_duplicidade=False,
            )


def _parse_args() -> argparse.Namespace:
    """Le argumentos da execucao local."""
    parser = argparse.ArgumentParser(description="CecilIA - Assistente academica (modo local)")
    parser.add_argument(
        "--comando", type=str, default="", help="Executa um comando especifico e encerra"
    )
    parser.add_argument("--destinatario", type=str, default="", help="Destino simulado da mensagem")
    parser.add_argument("--hora-atual", type=str, default="", help="Horario para /proxima (HH:MM)")
    parser.add_argument(
        "--versao-mock",
        type=str,
        default="atual",
        choices=["atual", "anterior"],
        help="Escolhe conjunto de dados simulados",
    )
    return parser.parse_args()


def main() -> int:
    """Executa CecilIA em modo local com dados simulados."""
    configurar_logs()
    args = _parse_args()

    comando = (args.comando or "").strip()
    destinatario = (args.destinatario or "").strip() or DESTINATARIO_PADRAO or "aluno_teste"
    hora_atual = (args.hora_atual or "").strip() or None
    versao_mock = (args.versao_mock or "atual").strip().lower()
    data_referencia = datetime.now().date()

    notificador = GerenciadorNotificacoes()
    repo = RepositorioAcademico()

    try:
        validar_configuracao()
        logging.info("Inicializando CecilIA.")
        contexto = carregar_contexto_academico(data_referencia, versao_mock)

        logging.info(
            "Eventos carregados: aulas=%s, provas=%s, avisos=%s",
            len(contexto.get("aulas", [])),
            len(contexto.get("provas", [])),
            len(contexto.get("avisos", [])),
        )

        _publicar_alertas_contexto(
            repo=repo,
            notificador=notificador,
            destinatario=destinatario,
            contexto=contexto,
            versao_mock=versao_mock,
        )

        repo.salvar_grade(contexto.get("aulas", []))
        repo.salvar_provas(contexto.get("provas", []))
        repo.salvar_avisos(contexto.get("avisos", []))

        if comando:
            _executar_comando(
                comando=comando,
                contexto=contexto,
                notificador=notificador,
                destinatario=destinatario,
                repo=repo,
                horario_atual=hora_atual,
            )
            return 0

        return _loop_interativo(contexto, notificador, destinatario, repo)

    except Exception as erro:  # noqa: BLE001
        logging.exception("Falha na execucao da CecilIA: %s", erro)
        _publicar_mensagem(
            notificador=notificador,
            destinatario=destinatario,
            chave=f"erro:{datetime.now().strftime('%Y-%m-%d')}",
            mensagem=formatar_mensagem_erro(),
            controlar_duplicidade=False,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
