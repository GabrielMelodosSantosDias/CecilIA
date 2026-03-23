"""Canais de envio plugaveis da CecilIA."""

from channels.base import CanalMensagem
from channels.factory import criar_canal_saida

__all__ = ["CanalMensagem", "criar_canal_saida"]
