"""Contrato de canal de envio de mensagens."""

from __future__ import annotations

from typing import Protocol


class CanalMensagem(Protocol):
    """Canal de entrega de mensagens para usuario final."""

    nome: str

    def enviar(self, destinatario: str, mensagem: str) -> dict[str, str | bool]:
        """Envia mensagem para destino configurado."""
