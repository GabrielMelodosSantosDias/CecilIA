"""Factory de canais de saida."""

from __future__ import annotations

from channels.base import CanalMensagem
from channels.terminal import CanalTerminal
from channels.whatsapp_web import CanalWhatsAppWeb
from channels.whatsapp_stub import CanalWhatsAppStub


def criar_canal_saida(tipo: str) -> CanalMensagem:
    """Cria canal de envio conforme configuracao."""
    tipo_limpo = (tipo or "").strip().lower()
    if tipo_limpo == "terminal":
        return CanalTerminal()
    if tipo_limpo == "whatsapp_stub":
        return CanalWhatsAppStub()
    if tipo_limpo == "whatsapp_web":
        return CanalWhatsAppWeb()
    raise ValueError(f"Canal de saida nao suportado: {tipo}")
