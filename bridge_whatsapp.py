"""Ponte CLI para integrar o WhatsApp (Node) com a logica da CecilIA (Python)."""

from __future__ import annotations

import argparse
import contextlib
import io
import logging
import os
import sys
from datetime import datetime

from bot.comandos import processar_comando
from bot.formatador import formatar_mensagem_erro
from config import PORTAL_PASSWORD, PORTAL_URL, PORTAL_USER
from sources import criar_fonte_dados


def _contexto_vazio() -> dict:
    """Contexto minimo para comandos que nao dependem de coleta."""
    return {
        "data_referencia": datetime.now().strftime("%d/%m/%Y"),
        "aulas": [],
        "provas": [],
        "avisos": [],
    }


def _coletar_contexto() -> dict:
    """Carrega contexto academico real usando obrigatoriamente o portal."""
    if not PORTAL_URL or not PORTAL_USER or not PORTAL_PASSWORD:
        raise ValueError("Configuracao do portal incompleta para uso via WhatsApp.")

    tipo_fonte = os.getenv("FONTE_DADOS_WHATSAPP", "portal").strip().lower() or "portal"
    if tipo_fonte != "portal":
        raise ValueError("FONTE_DADOS_WHATSAPP deve ser 'portal' para coleta real.")

    fonte = criar_fonte_dados("portal")
    data_ref = datetime.now().date()

    # Suprime prints internos do scraper para o Node receber apenas a mensagem final.
    with contextlib.redirect_stdout(io.StringIO()):
        contexto = fonte.carregar_contexto(data_ref)

    return contexto.para_dict()


def gerar_resposta(comando: str) -> str:
    """Executa um comando da CecilIA e retorna a mensagem final."""
    cmd = (comando or "").strip()
    if not cmd:
        return "Use /ajuda para ver os comandos disponiveis."

    if cmd.lower() == "/ajuda":
        return processar_comando(cmd, _contexto_vazio())

    contexto = _coletar_contexto()
    return processar_comando(cmd, contexto)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bridge CLI CecilIA WhatsApp")
    parser.add_argument("--comando", required=True, help="Comando recebido no WhatsApp")
    return parser.parse_args()


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass

    args = _parse_args()

    try:
        resposta = gerar_resposta(args.comando)
    except Exception as erro:  # noqa: BLE001
        logging.exception("Falha ao gerar resposta da CecilIA: %s", erro)
        resposta = formatar_mensagem_erro()

    print(resposta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
