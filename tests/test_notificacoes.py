"""Testes da camada de notificacoes e deduplicacao temporal."""

from __future__ import annotations

from bot.notificacoes import GerenciadorNotificacoes
from channels.base import CanalMensagem
from database.controle_envio import ControleEnvio


class CanalFalso(CanalMensagem):
    nome = "falso"

    def __init__(self) -> None:
        self.enviadas: list[tuple[str, str]] = []

    def enviar(self, destinatario: str, mensagem: str) -> dict[str, str | bool]:
        self.enviadas.append((destinatario, mensagem))
        return {"enviado": True, "destinatario": destinatario}


def test_enviar_com_controle_bloqueia_duplicado_na_janela(tmp_path) -> None:
    controle = ControleEnvio(caminho_banco=str(tmp_path / "cecilia.db"))
    canal = CanalFalso()
    gerenciador = GerenciadorNotificacoes(canal=canal, controle_envio=controle)

    r1 = gerenciador.enviar_com_controle(
        "aluno_a", "resumo_dia:2026-03-15", "mensagem x", janela_minutos=120
    )
    r2 = gerenciador.enviar_com_controle(
        "aluno_a", "resumo_dia:2026-03-15", "mensagem x", janela_minutos=120
    )
    r3 = gerenciador.enviar_com_controle(
        "aluno_b", "resumo_dia:2026-03-15", "mensagem x", janela_minutos=120
    )

    assert r1["enviado"] is True
    assert r2["enviado"] is False
    assert r2["motivo"] == "duplicado"
    assert r3["enviado"] is True
    assert len(canal.enviadas) == 2


def test_enviar_sem_controle_envia_sempre(tmp_path) -> None:
    controle = ControleEnvio(caminho_banco=str(tmp_path / "cecilia.db"))
    canal = CanalFalso()
    gerenciador = GerenciadorNotificacoes(canal=canal, controle_envio=controle)

    r1 = gerenciador.enviar_sem_controle("aluno_a", "mensagem 1")
    r2 = gerenciador.enviar_sem_controle("aluno_a", "mensagem 1")

    assert r1["enviado"] is True
    assert r2["enviado"] is True
    assert len(canal.enviadas) == 2
