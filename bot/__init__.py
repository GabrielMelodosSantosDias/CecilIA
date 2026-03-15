"""Camada de comunicacao da CecilIA."""

from bot.comandos import COMANDOS_SUPORTADOS, processar_comando
from bot.notificacoes import GerenciadorNotificacoes
from bot.whatsapp import enviar_mensagem

__all__ = [
    "COMANDOS_SUPORTADOS",
    "processar_comando",
    "GerenciadorNotificacoes",
    "enviar_mensagem",
]
