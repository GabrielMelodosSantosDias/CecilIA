"""Orquestracao de mensagens finais para o usuario."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from core.filtros import filtrar_aulas_da_semana, filtrar_aulas_do_dia
from core.ordenacao import obter_proxima_aula, ordenar_aulas_por_horario
from core.templates import (
    template_erro_consulta,
    template_proxima_aula,
    template_resumo_do_dia,
    template_sem_aulas,
    template_semana_academica,
)


def _resolver_data(valor: str | date | datetime | None) -> date:
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str) and valor.strip():
        return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
    return datetime.now().date()


def formatar_mensagem_hoje(
    aulas: list[dict], data_referencia: str | date | datetime | None = None
) -> str:
    """Monta mensagem do comando /hoje."""
    data_ref = _resolver_data(data_referencia)
    aulas_dia = ordenar_aulas_por_horario(filtrar_aulas_do_dia(aulas, data_ref))
    if not aulas_dia:
        return template_sem_aulas(data_ref)
    return template_resumo_do_dia(aulas_dia, data_ref)


def formatar_mensagem_amanha(
    aulas: list[dict],
    data_referencia: str | date | datetime | None = None,
) -> str:
    """Monta mensagem do comando /amanha."""
    data_ref = _resolver_data(data_referencia) + timedelta(days=1)
    aulas_dia = ordenar_aulas_por_horario(filtrar_aulas_do_dia(aulas, data_ref))
    if not aulas_dia:
        return template_sem_aulas(data_ref)
    return template_resumo_do_dia(aulas_dia, data_ref)


def formatar_mensagem_semana(
    aulas: list[dict],
    data_referencia: str | date | datetime | None = None,
) -> str:
    """Monta mensagem do comando /semana."""
    data_ref = _resolver_data(data_referencia)
    aulas_semana = filtrar_aulas_da_semana(aulas, data_ref)
    return template_semana_academica(aulas_semana, data_ref)


def formatar_mensagem_proxima(
    aulas: list[dict],
    horario_atual: str,
    data_referencia: str | date | datetime | None = None,
) -> str:
    """Monta mensagem do comando /proxima."""
    data_ref = _resolver_data(data_referencia)
    aulas_hoje = filtrar_aulas_do_dia(aulas, data_ref)
    aulas_ordenadas = ordenar_aulas_por_horario(aulas_hoje)
    proxima = obter_proxima_aula(aulas_ordenadas, horario_atual)
    return template_proxima_aula(proxima)


def formatar_mensagem_provas(provas: list[dict]) -> str:
    """Monta mensagem do comando /provas."""
    if not provas:
        return "📅 *CecilIA | Provas*\nNo momento, não encontrei provas cadastradas."

    linhas = ["📅 *CecilIA | Provas*", ""]
    for indice, prova in enumerate(provas, start=1):
        linhas.append(f"{indice}. {prova.get('descricao') or 'Avaliação acadêmica'}")
    return "\n".join(linhas)


def formatar_mensagem_ajuda() -> str:
    """Lista de comandos disponiveis para o usuario."""
    return "\n".join(
        [
            "✨ *CecilIA | Comandos disponíveis*",
            "/hoje - agenda do dia",
            "/amanha - agenda de amanhã",
            "/semana - visão semanal",
            "/proxima - próxima aula",
            "/provas - avaliações",
            "/ajuda - lista de comandos",
            "/sair - encerrar sessão local",
        ]
    )


def formatar_mensagem_erro() -> str:
    """Mensagem de erro amigavel."""
    return template_erro_consulta()
