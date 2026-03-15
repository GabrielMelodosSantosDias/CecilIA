"""Ponto de entrada da CecilIA: orquestracao de coleta, analise e mensagens."""

from __future__ import annotations

import argparse
import logging
from datetime import date, datetime
from pathlib import Path

from bot.comandos import processar_comando
from bot.formatador import formatar_mensagem_hoje, formatar_mensagem_erro
from bot.notificacoes import GerenciadorNotificacoes
from bot.whatsapp import enviar_mensagem
from config import (
    DESTINATARIO_PADRAO,
    HORARIOS_AGENDADOS,
    LOG_DIR,
    SIMULAR_ENVIO,
    modo_scheduler_ativo,
    validar_configuracao,
)
from core.comparador import detectar_mudancas_grade
from core.filtros import filtrar_aulas_do_dia
from core.ordenacao import ordenar_aulas_por_horario
from core.templates import template_alteracao_detectada, template_conflito_grade
from core.validacao import detectar_conflitos_grade
from database.repositorio import RepositorioAcademico
from scraper.avisos import coletar_avisos
from scraper.driver import criar_driver
from scraper.grade import coletar_grade
from scraper.login import fazer_login
from scraper.provas import coletar_provas
from scheduler.tarefas import executar_tarefas_agendadas


def configurar_logs() -> None:
    """Configura logs em terminal e arquivo."""
    Path(LOG_DIR).mkdir(parents=True, exist_ok=True)
    arquivo_log = Path(LOG_DIR) / "cecilia.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.FileHandler(arquivo_log, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def _imprimir_resumo_terminal(aulas_hoje: list[dict[str, str]]) -> None:
    """Resumo tecnico no terminal para depuracao."""
    if not aulas_hoje:
        logging.info("Nenhuma aula encontrada para o dia consultado.")
        return

    logging.info("Aulas do dia: %s", len(aulas_hoje))
    for aula in aulas_hoje:
        logging.info(
            "[%s-%s] %s | Sala: %s | Docente: %s",
            aula.get("hora_inicio") or "--:--",
            aula.get("hora_fim") or "--:--",
            aula.get("disciplina") or "Disciplina não informada",
            aula.get("sala") or "Não informada",
            aula.get("professor") or "Não informado",
        )


def _enviar_ou_simular(
    notificador: GerenciadorNotificacoes,
    destinatario: str,
    chave: str,
    mensagem: str,
    controlar_duplicidade: bool = True,
) -> dict:
    """Envia mensagem em modo simulado, com controle opcional de duplicidade."""
    if not SIMULAR_ENVIO:
        print("\n================ MENSAGEM GERADA (ENVIO DESATIVADO) ================")
        print(mensagem)
        print("===================================================================\n")
        return {"enviado": False, "motivo": "simulacao_desativada"}

    if not controlar_duplicidade:
        return enviar_mensagem(destinatario, mensagem)

    return notificador.enviar_com_controle(destinatario, chave, mensagem)


def _coletar_contexto_academico(driver, data_referencia: date) -> dict:
    """Coleta dados principais do portal em uma estrutura unica."""
    aulas = coletar_grade(driver, data_referencia)
    provas = coletar_provas(driver)
    avisos = coletar_avisos(driver)

    return {
        "data_referencia": data_referencia,
        "aulas": aulas,
        "provas": provas,
        "avisos": avisos,
    }


def executar_rotina(
    comando: str | None = None, destinatario: str | None = None, horario_atual: str | None = None
) -> int:
    """Executa rotina completa da CecilIA."""
    driver = None
    repo = RepositorioAcademico()
    notificador = GerenciadorNotificacoes()

    destino = destinatario or DESTINATARIO_PADRAO or "aluno_teste"
    data_referencia = datetime.now().date()

    try:
        if (comando or "").strip().lower() == "/ajuda":
            mensagem_ajuda = processar_comando(
                comando="/ajuda",
                contexto={
                    "aulas": [],
                    "provas": [],
                    "avisos": [],
                    "data_referencia": data_referencia,
                },
                horario_atual=horario_atual,
            )
            _enviar_ou_simular(
                notificador=notificador,
                destinatario=destino,
                chave=f"comando:/ajuda:{data_referencia.strftime('%Y-%m-%d')}",
                mensagem=mensagem_ajuda,
                controlar_duplicidade=False,
            )
            logging.info("Comando /ajuda executado sem necessidade de scraping.")
            return 0

        validar_configuracao()
        logging.info("Configuracao validada com sucesso.")

        driver = criar_driver()
        fazer_login(driver)
        logging.info("Login realizado com sucesso.")

        contexto = _coletar_contexto_academico(driver, data_referencia)

        aulas_hoje = ordenar_aulas_por_horario(
            filtrar_aulas_do_dia(contexto["aulas"], data_referencia)
        )
        _imprimir_resumo_terminal(aulas_hoje)

        # Compara grade nova vs anterior para detectar alteracoes.
        grade_anterior = repo.carregar_grade()
        mudancas = detectar_mudancas_grade(grade_anterior, contexto["aulas"])
        conflitos = detectar_conflitos_grade(contexto["aulas"])

        # Mensagem principal: comando simulado ou resumo de hoje.
        if comando:
            mensagem_principal = processar_comando(
                comando=comando,
                contexto=contexto,
                horario_atual=horario_atual,
            )
            chave_principal = f"comando:{comando}:{data_referencia.strftime('%Y-%m-%d')}"
        else:
            mensagem_principal = formatar_mensagem_hoje(contexto["aulas"], data_referencia)
            chave_principal = f"resumo_dia:{data_referencia.strftime('%Y-%m-%d')}"

        resultado_principal = _enviar_ou_simular(
            notificador=notificador,
            destinatario=destino,
            chave=chave_principal,
            mensagem=mensagem_principal,
            controlar_duplicidade=not comando,
        )
        logging.info("Mensagem principal | status=%s", resultado_principal)

        # Alerta de alteracoes relevantes.
        if any(
            [
                mudancas.get("novas_aulas"),
                mudancas.get("aulas_removidas"),
                mudancas.get("alteracoes_sala"),
                mudancas.get("alteracoes_horario"),
            ]
        ):
            mensagem_alteracao = template_alteracao_detectada(mudancas)
            chave_alteracao = f"alteracoes:{data_referencia.strftime('%Y-%m-%d')}"
            resultado_alteracao = _enviar_ou_simular(
                notificador, destino, chave_alteracao, mensagem_alteracao
            )
            logging.info("Mensagem alteracoes | status=%s", resultado_alteracao)

        # Alerta de conflito de grade.
        if conflitos:
            mensagem_conflito = template_conflito_grade(conflitos)
            chave_conflito = f"conflitos:{data_referencia.strftime('%Y-%m-%d')}"
            resultado_conflito = _enviar_ou_simular(
                notificador, destino, chave_conflito, mensagem_conflito
            )
            logging.info("Mensagem conflito | status=%s", resultado_conflito)

        # Persistencia do estado atual para comparacoes futuras.
        repo.salvar_grade(contexto["aulas"])
        repo.salvar_provas(contexto["provas"])
        repo.salvar_avisos(contexto["avisos"])
        repo.registrar_execucao(
            {
                "data_referencia": data_referencia.strftime("%d/%m/%Y"),
                "total_aulas": len(contexto["aulas"]),
                "total_provas": len(contexto["provas"]),
                "total_avisos": len(contexto["avisos"]),
                "comando": comando or "resumo_padrao",
            }
        )

        logging.info("Execucao finalizada com sucesso.")
        return 0

    except Exception as erro:  # noqa: BLE001
        logging.exception("Falha na rotina da CecilIA: %s", erro)

        mensagem_erro = formatar_mensagem_erro()
        chave_erro = f"erro:{data_referencia.strftime('%Y-%m-%d')}"
        try:
            _enviar_ou_simular(notificador, destino, chave_erro, mensagem_erro)
        except Exception as erro_secundario:  # noqa: BLE001
            logging.warning("Falha ao publicar mensagem de erro: %s", erro_secundario)

        return 1

    finally:
        if driver is not None:
            driver.quit()
            logging.info("Navegador encerrado.")


def _parse_args() -> argparse.Namespace:
    """Le argumentos de execucao."""
    parser = argparse.ArgumentParser(description="CecilIA - Assistente acadêmica da Unisanta")
    parser.add_argument(
        "--comando",
        type=str,
        default="",
        help="Comando simulado (/hoje, /amanha, /semana, /proxima, /provas, /ajuda)",
    )
    parser.add_argument("--destinatario", type=str, default="", help="Destino simulado da mensagem")
    parser.add_argument(
        "--hora-atual", type=str, default="", help="Horario atual para comando /proxima (HH:MM)"
    )
    return parser.parse_args()


def main() -> int:
    """Seleciona execucao unica ou scheduler."""
    configurar_logs()
    args = _parse_args()

    comando = args.comando.strip() if args.comando else None
    destinatario = args.destinatario.strip() or None
    hora_atual = args.hora_atual.strip() or None

    if modo_scheduler_ativo() and not comando:
        executar_tarefas_agendadas(
            callback=lambda: executar_rotina(
                comando=None,
                destinatario=destinatario,
                horario_atual=hora_atual,
            ),
            horarios_agendados=HORARIOS_AGENDADOS,
        )
        return 0

    return executar_rotina(
        comando=comando,
        destinatario=destinatario,
        horario_atual=hora_atual,
    )


if __name__ == "__main__":
    raise SystemExit(main())
