"""Testes da camada de ordenacao temporal."""

from __future__ import annotations

from core.ordenacao import horario_atual_local, obter_proxima_aula, ordenar_aulas_por_horario


def test_ordenar_aulas_por_horario_usa_hora_inicio_ou_horario() -> None:
    """Deve ordenar por horario inicial mesmo com formatos diferentes."""
    aulas = [
        {
            "disciplina": "AULA B",
            "horario": "20:00 - 20:50",
            "data": "15/03/2026",
        },
        {
            "disciplina": "AULA A",
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "data": "15/03/2026",
        },
    ]

    resultado = ordenar_aulas_por_horario(aulas)

    assert resultado[0]["disciplina"].lower() == "aula a"
    assert resultado[1]["disciplina"].lower() == "aula b"


def test_obter_proxima_aula_retorna_primeira_futura(aulas_exemplo: list[dict[str, str]]) -> None:
    """Deve retornar a primeira aula com inicio maior que horario atual."""
    hoje = [aula for aula in aulas_exemplo if aula["data"] == "15/03/2026"]

    proxima = obter_proxima_aula(hoje, "19:00")

    assert proxima is not None
    assert proxima["hora_inicio"] == "20:00"
    assert "Introducao" in proxima["disciplina"]


def test_horario_atual_local_formato_hh_mm() -> None:
    horario = horario_atual_local()
    assert len(horario) == 5
    assert horario[2] == ":"
