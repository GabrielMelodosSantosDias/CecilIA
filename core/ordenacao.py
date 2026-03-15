"""Funcoes de ordenacao e busca temporal da CecilIA."""

from __future__ import annotations

from datetime import datetime

from core.normalizacao import extrair_hora_inicio_fim, normalizar_aula


def _minutos_do_horario(hora: str) -> int:
    """Converte HH:MM em minutos desde 00:00."""
    if not hora or ":" not in hora:
        return 10_000
    try:
        h, m = hora.split(":", 1)
        return int(h) * 60 + int(m)
    except ValueError:
        return 10_000


def ordenar_aulas_por_horario(aulas: list[dict]) -> list[dict[str, str]]:
    """Ordena aulas pelo horario inicial."""
    normalizadas = [normalizar_aula(aula) for aula in aulas]

    def chave(item: dict[str, str]) -> tuple[int, str]:
        inicio = (item.get("hora_inicio") or "").strip()
        if not inicio:
            inicio, _ = extrair_hora_inicio_fim(item.get("horario") or "")
        return _minutos_do_horario(inicio), (item.get("disciplina") or "").lower()

    return sorted(normalizadas, key=chave)


def obter_proxima_aula(aulas: list[dict], horario_atual: str) -> dict[str, str] | None:
    """Retorna a proxima aula futura em relacao ao horario atual."""
    ordenadas = ordenar_aulas_por_horario(aulas)
    referencia = _minutos_do_horario(horario_atual)

    for aula in ordenadas:
        inicio = (aula.get("hora_inicio") or "").strip()
        if not inicio:
            inicio, _ = extrair_hora_inicio_fim(aula.get("horario") or "")
        if _minutos_do_horario(inicio) > referencia:
            return aula

    return None


def horario_atual_local() -> str:
    """Retorna horario local no formato HH:MM."""
    return datetime.now().strftime("%H:%M")
