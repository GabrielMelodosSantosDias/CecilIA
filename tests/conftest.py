"""Fixtures compartilhadas dos testes da CecilIA."""

from __future__ import annotations

import pytest


@pytest.fixture
def aulas_exemplo() -> list[dict[str, str]]:
    """Lista base de aulas para testes unitarios."""
    return [
        {
            "data": "15/03/2026",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "FISICA APLICADA",
            "sala": "415 - SALA DE AULA - UNIV",
            "professor": "MARIO EDUARDO DE MATOS",
            "dia_semana": "domingo",
        },
        {
            "data": "15/03/2026",
            "hora_inicio": "20:00",
            "hora_fim": "20:50",
            "disciplina": "INTRODUCAO A COMPUTACAO",
            "sala": "515 - LAB.ENGENHARIA",
            "professor": "YURI SILVA CRUZ STORINO",
            "dia_semana": "domingo",
        },
        {
            "data": "16/03/2026",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "QUIMICA ORGANICA",
            "sala": "520 - SALA DE AULA - UNIV",
            "professor": "MARIA ALVES",
            "dia_semana": "segunda",
        },
    ]
