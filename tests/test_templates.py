"""Testes dos templates de comunicacao."""

from __future__ import annotations

from core.templates import (
    gerar_resumo_do_dia,
    template_alteracao_detectada,
    template_conflito_grade,
    template_erro_consulta,
    template_proxima_aula,
    template_resumo_do_dia,
    template_sem_aulas,
    template_semana_academica,
)


def test_template_resumo_do_dia_com_aulas(aulas_exemplo: list[dict[str, str]]) -> None:
    aulas_hoje = [item for item in aulas_exemplo if item["data"] == "15/03/2026"]
    mensagem = template_resumo_do_dia(aulas_hoje, "15/03/2026")
    assert "Agenda de hoje" in mensagem
    assert "Total de compromissos" in mensagem


def test_template_sem_aulas() -> None:
    mensagem = template_sem_aulas("16/03/2026")
    assert "não encontrei aulas programadas" in mensagem.lower()


def test_template_proxima_aula_sem_item() -> None:
    mensagem = template_proxima_aula(None)
    assert "não há aulas futuras" in mensagem.lower()


def test_template_semana_academica_vazio() -> None:
    mensagem = template_semana_academica([], "15/03/2026")
    assert "Nenhum compromisso acadêmico" in mensagem


def test_template_alteracao_detectada_com_itens() -> None:
    mudancas = {
        "novas_aulas": [{"disciplina": "A"}],
        "aulas_removidas": [],
        "alteracoes_sala": [{"tipo": "mudanca_sala"}],
        "alteracoes_horario": [],
    }
    mensagem = template_alteracao_detectada(mudancas)
    assert "Alterações detectadas" in mensagem
    assert "Novas aulas: 1" in mensagem


def test_template_conflito_grade_sem_conflito() -> None:
    mensagem = template_conflito_grade([])
    assert "Nenhum conflito de horário" in mensagem


def test_template_erro_consulta() -> None:
    mensagem = template_erro_consulta()
    assert "não consegui consultar" in mensagem.lower()


def test_gerar_resumo_do_dia_vazio() -> None:
    resumo = gerar_resumo_do_dia([])
    assert resumo["quantidade"] == 0
