"""Camada de notificacoes da CecilIA com controle avancado de duplicidade."""

from __future__ import annotations

from channels.base import CanalMensagem
from channels.terminal import CanalTerminal
from database.controle_envio import ControleEnvio

JANELA_PADRAO_MINUTOS = 60
REGRAS_JANELA_MINUTOS = {
    "resumo_dia": 24 * 60,
    "resumo_amanha": 12 * 60,
    "resumo_semana": 6 * 60,
    "proxima_aula": 45,
    "provas": 6 * 60,
    "alteracoes": 4 * 60,
    "conflitos": 6 * 60,
    "erro": 30,
    "ajuda": 5,
}


class GerenciadorNotificacoes:
    """Orquestra envio por canal com deduplicacao por janela temporal."""

    def __init__(
        self,
        canal: CanalMensagem | None = None,
        controle_envio: ControleEnvio | None = None,
    ) -> None:
        self.canal = canal or CanalTerminal()
        self.controle = controle_envio or ControleEnvio()

    @staticmethod
    def _tipo_da_chave(chave: str) -> str:
        return (chave or "geral").split(":", 1)[0].strip().lower() or "geral"

    def _janela_para_chave(self, chave: str) -> int:
        tipo = self._tipo_da_chave(chave)
        return REGRAS_JANELA_MINUTOS.get(tipo, JANELA_PADRAO_MINUTOS)

    def enviar_com_controle(
        self,
        destinatario: str,
        chave: str,
        mensagem: str,
        janela_minutos: int | None = None,
    ) -> dict[str, str | bool]:
        """Envia apenas se nao houver duplicidade dentro da janela configurada."""
        janela = janela_minutos or self._janela_para_chave(chave)
        if self.controle.ja_enviado(
            chave=chave,
            mensagem=mensagem,
            destinatario=destinatario,
            janela_minutos=janela,
        ):
            return {
                "enviado": False,
                "motivo": "duplicado",
                "chave": chave,
                "janela_minutos": janela,
            }

        resultado = self.canal.enviar(destinatario, mensagem)
        if resultado.get("enviado"):
            self.controle.registrar_envio(
                chave=chave,
                mensagem=mensagem,
                destinatario=destinatario,
            )
        return resultado

    def enviar_sem_controle(self, destinatario: str, mensagem: str) -> dict[str, str | bool]:
        """Envia mensagem sem deduplicacao."""
        return self.canal.enviar(destinatario, mensagem)
