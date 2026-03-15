"""Testes do roteamento de comandos simulados."""

from __future__ import annotations

from bot.comandos import processar_comando
from core.normalizacao import remover_acentos


def _limpo(texto: str) -> str:
    return remover_acentos(texto).lower()


def test_comando_invalido_retorna_ajuda_curta() -> None:
    mensagem = processar_comando("/invalido", contexto={})
    limpo = _limpo(mensagem)
    assert "comando nao reconhecido" in limpo
    assert "/ajuda" in limpo


def test_comando_ajuda_retorna_lista() -> None:
    mensagem = processar_comando("/ajuda", contexto={})
    limpo = _limpo(mensagem)
    assert "comandos disponiveis" in limpo
    assert "/hoje" in limpo
    assert "/proxima" in limpo


def test_comando_proxima_considera_horario_informado(aulas_exemplo: list[dict[str, str]]) -> None:
    mensagem = processar_comando(
        "/proxima",
        contexto={"aulas": aulas_exemplo, "data_referencia": "15/03/2026"},
        horario_atual="19:00",
    )
    limpo = _limpo(mensagem)
    assert "proxima aula" in limpo
    assert "20:00" in limpo
