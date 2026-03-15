"""Testes de validacao e conflito de grade."""

from __future__ import annotations

from core.validacao import detectar_conflitos_grade


def test_detectar_conflito_de_horario() -> None:
    aulas = [
        {
            "data": "15/03/2026",
            "hora_inicio": "19:00",
            "hora_fim": "20:00",
            "disciplina": "AULA A",
        },
        {
            "data": "15/03/2026",
            "hora_inicio": "19:30",
            "hora_fim": "20:30",
            "disciplina": "AULA B",
        },
    ]

    conflitos = detectar_conflitos_grade(aulas)

    assert len(conflitos) == 1
    assert conflitos[0]["aula_1"]["disciplina"].lower() == "aula a"
    assert conflitos[0]["aula_2"]["disciplina"].lower() == "aula b"


def test_nao_detectar_conflito_em_horarios_separados() -> None:
    aulas = [
        {
            "data": "15/03/2026",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "AULA A",
        },
        {
            "data": "15/03/2026",
            "hora_inicio": "20:00",
            "hora_fim": "20:50",
            "disciplina": "AULA B",
        },
    ]

    conflitos = detectar_conflitos_grade(aulas)
    assert conflitos == []
