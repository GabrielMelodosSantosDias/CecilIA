"""Testes do canal simulado de WhatsApp."""

from __future__ import annotations

from bot.whatsapp import enviar_mensagem


def test_enviar_mensagem_simulada_retorna_status() -> None:
    resultado = enviar_mensagem("aluno_teste", "mensagem de teste")
    assert resultado["enviado"] is True
    assert resultado["destinatario"] == "aluno_teste"
