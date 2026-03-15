"""Coleta de avisos e comunicados no portal."""

from __future__ import annotations

from datetime import date, datetime

from scraper.mock_data import obter_avisos_simulados
from scraper.eventos import coletar_eventos


def coletar_avisos(driver) -> list[dict[str, str]]:
    """Coleta avisos reaproveitando rotina de eventos."""
    if driver is None:
        return coletar_avisos_simulados()

    eventos = coletar_eventos(driver)
    avisos: list[dict[str, str]] = []

    for evento in eventos:
        avisos.append(
            {
                "titulo": (evento.get("titulo") or "").strip(),
                "data": (evento.get("data") or "").strip(),
                "descricao": (evento.get("disciplina") or "").strip(),
            }
        )

    return avisos


def coletar_avisos_simulados(data_referencia: date | None = None) -> list[dict[str, str]]:
    """Retorna avisos em modo simulado."""
    referencia = data_referencia or datetime.now().date()
    return obter_avisos_simulados(referencia)
