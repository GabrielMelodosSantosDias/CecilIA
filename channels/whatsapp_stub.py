"""Canal stub de WhatsApp para futura integracao real."""

from __future__ import annotations

from bot.whatsapp import enviar_mensagem
from channels.base import CanalMensagem


class CanalWhatsAppStub(CanalMensagem):
    """Canal com mesma interface do envio futuro para WhatsApp real."""

    nome = "whatsapp_stub"

    def enviar(self, destinatario: str, mensagem: str) -> dict[str, str | bool]:
        return enviar_mensagem(destinatario, mensagem)
