"""Testes da camada de notificacao e deduplicacao."""

from __future__ import annotations

import bot.notificacoes as modulo_notificacoes
from bot.notificacoes import GerenciadorNotificacoes
from database.controle_envio import ControleEnvio


def test_enviar_com_controle_bloqueia_duplicado_por_destinatario(tmp_path, monkeypatch) -> None:
    enviados: list[tuple[str, str]] = []

    def fake_enviar(destinatario: str, mensagem: str) -> dict[str, str | bool]:
        enviados.append((destinatario, mensagem))
        return {"enviado": True, "destinatario": destinatario}

    monkeypatch.setattr(modulo_notificacoes, "enviar_mensagem", fake_enviar)

    controle = ControleEnvio(caminho_arquivo=str(tmp_path / "controle_envio_teste.json"))
    gerenciador = GerenciadorNotificacoes(controle_envio=controle)

    r1 = gerenciador.enviar_com_controle("aluno_a", "resumo_dia:2026-03-15", "mensagem x")
    r2 = gerenciador.enviar_com_controle("aluno_a", "resumo_dia:2026-03-15", "mensagem x")
    r3 = gerenciador.enviar_com_controle("aluno_b", "resumo_dia:2026-03-15", "mensagem x")

    assert r1["enviado"] is True
    assert r2["enviado"] is False
    assert r2["motivo"] == "duplicado"
    assert r3["enviado"] is True
    assert len(enviados) == 2
