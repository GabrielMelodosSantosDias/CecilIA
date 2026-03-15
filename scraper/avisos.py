"""Coleta de avisos e comunicados no portal."""

from __future__ import annotations

from scraper.eventos import coletar_eventos


def coletar_avisos(driver) -> list[dict[str, str]]:
    """Coleta avisos reaproveitando rotina de eventos."""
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
