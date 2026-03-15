"""Testes da camada de formatacao de mensagens."""

from __future__ import annotations

from bot.formatador import (
    formatar_mensagem_hoje,
    formatar_mensagem_proxima,
)
from core.normalizacao import remover_acentos


def _texto_limpo(texto: str) -> str:
    return remover_acentos(texto).lower()


def test_formatar_mensagem_hoje_filtra_apenas_data_alvo(
    aulas_exemplo: list[dict[str, str]],
) -> None:
    mensagem = formatar_mensagem_hoje(aulas_exemplo, "15/03/2026")
    limpo = _texto_limpo(mensagem)

    assert "agenda de hoje" in limpo
    assert "fisica aplicada" in limpo
    assert "introducao a computacao" in limpo
    assert "quimica organica" not in limpo


def test_formatar_mensagem_proxima_respeita_data_referencia() -> None:
    aulas = [
        {
            "data": "16/03/2026",
            "hora_inicio": "18:00",
            "hora_fim": "18:50",
            "disciplina": "QUIMICA ORGANICA",
        },
        {
            "data": "15/03/2026",
            "hora_inicio": "20:00",
            "hora_fim": "20:50",
            "disciplina": "FISICA APLICADA",
        },
    ]

    mensagem = formatar_mensagem_proxima(aulas, horario_atual="19:00", data_referencia="15/03/2026")
    limpo = _texto_limpo(mensagem)

    assert "proxima aula" in limpo
    assert "20:00" in limpo
    assert "fisica aplicada" in limpo
    assert "quimica organica" not in limpo


def test_formatar_mensagem_hoje_sem_aulas() -> None:
    mensagem = formatar_mensagem_hoje([], "15/03/2026")
    limpo = _texto_limpo(mensagem)

    assert "agenda de hoje" in limpo
    assert "nao encontrei aulas programadas" in limpo
