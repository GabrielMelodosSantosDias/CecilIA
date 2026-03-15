"""Camada de notificacoes da CecilIA com controle de duplicidade."""

from __future__ import annotations

from bot.whatsapp import enviar_mensagem
from database.controle_envio import ControleEnvio


class GerenciadorNotificacoes:
    """Envia notificacoes simuladas com controle de repeticao."""

    def __init__(self, controle_envio: ControleEnvio | None = None) -> None:
        self.controle = controle_envio or ControleEnvio()

    @staticmethod
    def _chave_por_destinatario(destinatario: str, chave: str) -> str:
        """Isola controle de duplicidade por destinatario."""
        return f"{(destinatario or '').strip().lower()}::{(chave or '').strip()}"

    def enviar_com_controle(
        self, destinatario: str, chave: str, mensagem: str
    ) -> dict[str, str | bool]:
        """Envia mensagem apenas se hash ainda nao foi registrado para a chave."""
        chave_controle = self._chave_por_destinatario(destinatario, chave)

        if self.controle.ja_enviado(chave_controle, mensagem):
            return {
                "enviado": False,
                "motivo": "duplicado",
                "chave": chave,
            }

        resultado = enviar_mensagem(destinatario, mensagem)
        if resultado.get("enviado"):
            self.controle.registrar_envio(chave_controle, mensagem)

        return resultado

    def enviar_resumo_diario(
        self, destinatario: str, data_referencia: str, mensagem: str
    ) -> dict[str, str | bool]:
        """Envia resumo diário com chave fixa de data."""
        chave = f"resumo_dia:{data_referencia}"
        return self.enviar_com_controle(destinatario, chave, mensagem)

    def enviar_alerta_alteracao(
        self, destinatario: str, data_referencia: str, mensagem: str
    ) -> dict[str, str | bool]:
        """Envia alerta de alterações com chave de data."""
        chave = f"alteracao_grade:{data_referencia}"
        return self.enviar_com_controle(destinatario, chave, mensagem)

    def enviar_alerta_conflito(
        self, destinatario: str, data_referencia: str, mensagem: str
    ) -> dict[str, str | bool]:
        """Envia alerta de conflito de grade."""
        chave = f"conflito_grade:{data_referencia}"
        return self.enviar_com_controle(destinatario, chave, mensagem)
