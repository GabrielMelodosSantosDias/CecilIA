"""Testes adicionais de regras de negocio para aumentar cobertura."""

from __future__ import annotations

from core.filtros import filtrar_aulas_da_semana
from core.validacao import validar_aula


def test_filtrar_aulas_da_semana_retorna_intervalo_correto(
    aulas_exemplo: list[dict[str, str]],
) -> None:
    resultado = filtrar_aulas_da_semana(aulas_exemplo, "15/03/2026")
    assert len(resultado) >= 1


def test_validar_aula_detecta_campos_ausentes() -> None:
    ok, erros = validar_aula({"disciplina": "", "hora_inicio": "", "hora_fim": "", "data": ""})
    assert ok is False
    assert "hora_inicio ausente" in erros
