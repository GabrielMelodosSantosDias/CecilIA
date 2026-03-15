"""Processamento de comandos simulados da CecilIA."""

from __future__ import annotations

from core.ordenacao import horario_atual_local
from bot.formatador import (
    formatar_mensagem_ajuda,
    formatar_mensagem_amanha,
    formatar_mensagem_erro,
    formatar_mensagem_hoje,
    formatar_mensagem_provas,
    formatar_mensagem_proxima,
    formatar_mensagem_semana,
)

COMANDOS_SUPORTADOS = {"/hoje", "/amanha", "/semana", "/proxima", "/provas", "/ajuda"}


def processar_comando(comando: str, contexto: dict, horario_atual: str | None = None) -> str:
    """Processa comando de forma simulada e retorna a mensagem final."""
    cmd = (comando or "").strip().lower()
    aulas = contexto.get("aulas", [])
    provas = contexto.get("provas", [])
    data_referencia = contexto.get("data_referencia")

    if cmd not in COMANDOS_SUPORTADOS:
        return "⚠️ Comando não reconhecido.\nUse /ajuda para ver os comandos disponíveis."

    if cmd == "/hoje":
        return formatar_mensagem_hoje(aulas, data_referencia)
    if cmd == "/amanha":
        return formatar_mensagem_amanha(aulas, data_referencia)
    if cmd == "/semana":
        return formatar_mensagem_semana(aulas, data_referencia)
    if cmd == "/proxima":
        return formatar_mensagem_proxima(
            aulas,
            horario_atual or horario_atual_local(),
            data_referencia=data_referencia,
        )
    if cmd == "/provas":
        return formatar_mensagem_provas(provas)
    if cmd == "/ajuda":
        return formatar_mensagem_ajuda()

    return formatar_mensagem_erro()
