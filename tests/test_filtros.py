"""Testes da camada de filtros."""

from __future__ import annotations

from datetime import date

from core.filtros import filtrar_aulas_do_dia


def test_filtrar_aulas_do_dia_por_data_exata(aulas_exemplo: list[dict[str, str]]) -> None:
    """Deve manter apenas aulas da data consultada."""
    resultado = filtrar_aulas_do_dia(aulas_exemplo, date(2026, 3, 15))

    assert len(resultado) == 2
    assert all(item["data"] == "15/03/2026" for item in resultado)


def test_filtrar_aulas_do_dia_por_coluna_selecionada() -> None:
    """Quando nao houver data, deve usar coluna selecionada como fallback."""
    aulas = [
        {
            "disciplina": "FISICA APLICADA",
            "coluna_selecionada": "true",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
        }
    ]

    resultado = filtrar_aulas_do_dia(aulas, date(2026, 3, 15))

    assert len(resultado) == 1
    assert resultado[0]["data"] == "15/03/2026"


def test_filtrar_aulas_do_dia_por_dia_semana() -> None:
    """Quando nao houver data, deve filtrar por dia da semana da referencia."""
    aulas = [
        {
            "disciplina": "LABORATORIO",
            "dia_semana": "domingo",
            "hora_inicio": "21:00",
            "hora_fim": "21:50",
        },
        {
            "disciplina": "ALGORITMOS",
            "dia_semana": "segunda",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
        },
    ]

    resultado = filtrar_aulas_do_dia(aulas, date(2026, 3, 15))  # domingo

    assert len(resultado) == 1
    assert resultado[0]["disciplina"].lower() == "laboratorio"
    assert resultado[0]["data"] == "15/03/2026"
