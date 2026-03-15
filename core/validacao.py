"""Funcoes de validacao de dados academicos."""

from __future__ import annotations

from core.normalizacao import extrair_hora_inicio_fim, normalizar_aula


def validar_aula(aula: dict) -> tuple[bool, list[str]]:
    """Valida campos essenciais de uma aula."""
    item = normalizar_aula(aula)
    erros: list[str] = []

    if not item.get("disciplina"):
        erros.append("disciplina ausente")
    if not item.get("hora_inicio"):
        erros.append("hora_inicio ausente")
    if not item.get("hora_fim"):
        erros.append("hora_fim ausente")
    if not item.get("data"):
        erros.append("data ausente")

    return len(erros) == 0, erros


def _minutos(hora: str) -> int:
    """Converte HH:MM para minutos."""
    if not hora or ":" not in hora:
        return -1
    try:
        h, m = hora.split(":", 1)
        return int(h) * 60 + int(m)
    except ValueError:
        return -1


def detectar_conflitos_grade(aulas: list[dict]) -> list[dict[str, dict[str, str]]]:
    """Detecta aulas com sobreposicao de horario no mesmo dia."""
    normalizadas = [normalizar_aula(aula) for aula in aulas]
    conflitos: list[dict[str, dict[str, str]]] = []

    for i in range(len(normalizadas)):
        aula_a = normalizadas[i]
        inicio_a = _minutos(aula_a.get("hora_inicio") or "")
        fim_a = _minutos(aula_a.get("hora_fim") or "")
        if inicio_a < 0 or fim_a < 0:
            inicio_a, fim_a = [
                _minutos(valor) for valor in extrair_hora_inicio_fim(aula_a.get("horario") or "")
            ]

        for j in range(i + 1, len(normalizadas)):
            aula_b = normalizadas[j]

            if (aula_a.get("data") or "") != (aula_b.get("data") or ""):
                continue

            inicio_b = _minutos(aula_b.get("hora_inicio") or "")
            fim_b = _minutos(aula_b.get("hora_fim") or "")
            if inicio_b < 0 or fim_b < 0:
                inicio_b, fim_b = [
                    _minutos(valor)
                    for valor in extrair_hora_inicio_fim(aula_b.get("horario") or "")
                ]

            if inicio_a < fim_b and inicio_b < fim_a:
                conflitos.append({"aula_1": aula_a, "aula_2": aula_b})

    return conflitos
