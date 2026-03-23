"""Testes de factories de canais e fontes de dados."""

from __future__ import annotations

from datetime import date

from channels.factory import criar_canal_saida
from sources.factory import criar_fonte_dados
import pytest


def test_factory_canal_terminal() -> None:
    canal = criar_canal_saida("terminal")
    resultado = canal.enviar("destino", "mensagem de teste")
    assert resultado["enviado"] is True


def test_factory_canal_whatsapp_stub() -> None:
    canal = criar_canal_saida("whatsapp_stub")
    resultado = canal.enviar("destino", "mensagem de teste")
    assert resultado["enviado"] is True


def test_factory_canal_whatsapp_web() -> None:
    canal = criar_canal_saida("whatsapp_web")
    assert canal.nome == "whatsapp_web"


def test_factory_fonte_mock_carrega_contexto() -> None:
    fonte = criar_fonte_dados("mock")
    contexto = fonte.carregar_contexto(data_referencia=date(2026, 3, 15))
    assert len(contexto.aulas) > 0
    assert len(contexto.provas) > 0
    assert len(contexto.avisos) > 0


def test_factory_canal_tipo_invalido() -> None:
    with pytest.raises(ValueError):
        criar_canal_saida("invalido")


def test_factory_fonte_tipo_invalido() -> None:
    with pytest.raises(ValueError):
        criar_fonte_dados("invalida")
