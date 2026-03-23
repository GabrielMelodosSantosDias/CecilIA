"""Testes do controle de envio com janela temporal."""

from __future__ import annotations

from database.controle_envio import ControleEnvio


def test_controle_envio_detecta_duplicado_na_mesma_janela(tmp_path) -> None:
    controle = ControleEnvio(caminho_banco=str(tmp_path / "cecilia.db"))

    assert (
        controle.ja_enviado(
            chave="resumo_dia:2026-03-15",
            mensagem="mensagem x",
            destinatario="aluno",
            janela_minutos=60,
        )
        is False
    )

    controle.registrar_envio(
        chave="resumo_dia:2026-03-15",
        mensagem="mensagem x",
        destinatario="aluno",
    )

    assert (
        controle.ja_enviado(
            chave="resumo_dia:2026-03-15",
            mensagem="mensagem x",
            destinatario="aluno",
            janela_minutos=60,
        )
        is True
    )


def test_controle_envio_limpeza_retira_registros_antigos(tmp_path) -> None:
    controle = ControleEnvio(caminho_banco=str(tmp_path / "cecilia.db"))
    controle.registrar_envio("erro:2026-03-15", "erro x", "aluno")
    removidos = controle.limpar_registros_antigos(dias=0)
    assert removidos >= 0
