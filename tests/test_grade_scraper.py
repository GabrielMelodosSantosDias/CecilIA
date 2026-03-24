"""Testes do scraper de grade."""

from __future__ import annotations

from datetime import date

import scraper.grade as grade_mod


def test_aula_valida_rejeita_disciplina_nao_informada() -> None:
    item = {
        "data": "23/03/2026",
        "hora_inicio": "19:00",
        "hora_fim": "19:50",
        "disciplina": "Disciplina não informada",
    }

    assert grade_mod._aula_valida(item) is False


def test_aula_valida_rejeita_data_vazia() -> None:
    item = {
        "data": "",
        "hora_inicio": "19:00",
        "hora_fim": "19:50",
        "disciplina": "Física Aplicada",
    }

    assert grade_mod._aula_valida(item) is False


def test_coletar_grade_descarta_registro_incompleto(monkeypatch) -> None:
    """Deve remover aulas sem disciplina real antes de retornar contexto."""

    def _coletar_horarios_fake(_driver):
        return [
            {
                "data": "23/03/2026",
                "hora_inicio": "19:00",
                "hora_fim": "19:50",
                "disciplina": "FÍSICA APLICADA",
                "sala": "415 - SALA DE AULA - UNIV",
                "professor": "MARIO EDUARDO DE MATOS",
                "horario": "19:00 - 19:50",
            },
            {
                "data": "",
                "hora_inicio": "20:50",
                "hora_fim": "21:40",
                "disciplina": "",
                "sala": "",
                "professor": "",
                "horario": "20:50 - 21:40",
            },
        ]

    monkeypatch.setattr(grade_mod, "abrir_quadro_horarios", lambda _driver: None)
    monkeypatch.setattr(grade_mod, "coletar_horarios", _coletar_horarios_fake)
    monkeypatch.setattr(grade_mod, "normalizar_horarios", lambda itens: itens)
    monkeypatch.setattr(grade_mod, "deduplicar_horarios", lambda itens: itens)

    resultado = grade_mod.coletar_grade(driver=object(), data_referencia=date(2026, 3, 23))

    assert len(resultado) == 1
    assert resultado[0]["disciplina"] == "Física Aplicada"
