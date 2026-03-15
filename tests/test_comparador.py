"""Testes da deteccao de mudancas entre snapshots."""

from __future__ import annotations

from core.comparador import detectar_mudancas_grade


def test_detectar_mudancas_novas_removidas_e_sala() -> None:
    antigas = [
        {
            "data": "15/03/2026",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "FISICA APLICADA",
            "sala": "SALA 101",
        },
        {
            "data": "15/03/2026",
            "hora_inicio": "20:00",
            "hora_fim": "20:50",
            "disciplina": "CALCULO I",
            "sala": "SALA 102",
        },
    ]
    novas = [
        {
            "data": "15/03/2026",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "FISICA APLICADA",
            "sala": "SALA 103",
        },
        {
            "data": "15/03/2026",
            "hora_inicio": "21:00",
            "hora_fim": "21:50",
            "disciplina": "ALGORITMOS",
            "sala": "SALA 201",
        },
    ]

    mudancas = detectar_mudancas_grade(antigas, novas)

    assert len(mudancas["novas_aulas"]) == 1
    assert len(mudancas["aulas_removidas"]) == 1
    assert len(mudancas["alteracoes_sala"]) == 1
    assert len(mudancas["alteracoes_horario"]) == 0


def test_detectar_mudanca_de_horario() -> None:
    antigas = [
        {
            "data": "15/03/2026",
            "hora_inicio": "20:00",
            "hora_fim": "20:50",
            "disciplina": "CALCULO I",
            "sala": "SALA 102",
        },
    ]
    novas = [
        {
            "data": "15/03/2026",
            "hora_inicio": "21:00",
            "hora_fim": "21:50",
            "disciplina": "CALCULO I",
            "sala": "SALA 102",
        },
    ]

    mudancas = detectar_mudancas_grade(antigas, novas)

    assert len(mudancas["alteracoes_horario"]) == 1
    assert mudancas["alteracoes_horario"][0]["disciplina"] == "Calculo I"
