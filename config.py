"""Configuracoes centrais do projeto CecilIA."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def _to_bool(valor: str | None, padrao: bool = False) -> bool:
    """Converte texto para booleano."""
    if valor is None:
        return padrao
    return valor.strip().lower() in {"1", "true", "sim", "yes", "y", "on"}


def _to_int(valor: str | None, padrao: int) -> int:
    """Converte texto para inteiro com fallback."""
    if valor is None or not valor.strip():
        return padrao
    try:
        return int(valor)
    except ValueError as erro:
        raise ValueError(f"Valor inteiro invalido: '{valor}'.") from erro


def _to_lista(valor: str | None, padrao: list[str] | None = None) -> list[str]:
    """Converte CSV em lista limpa."""
    if valor is None or not valor.strip():
        return list(padrao or [])
    return [item.strip() for item in valor.split(",") if item.strip()]


PORTAL_URL = os.getenv("PORTAL_URL", "").strip()
PORTAL_USER = os.getenv("PORTAL_USER", "").strip()
PORTAL_PASSWORD = os.getenv("PORTAL_PASSWORD", "").strip()
MODO_SIMULADO = _to_bool(os.getenv("MODO_SIMULADO"), padrao=True)

HEADLESS = _to_bool(os.getenv("HEADLESS"), padrao=True)
TIMEOUT = _to_int(os.getenv("TIMEOUT"), padrao=30)
CHROME_USER_DATA_DIR = os.getenv("CHROME_USER_DATA_DIR", "").strip()
CHROME_PROFILE = os.getenv("CHROME_PROFILE", "").strip()
CHROME_FALLBACK_USER_DATA_DIR = os.getenv(
    "CHROME_FALLBACK_USER_DATA_DIR", ".chrome-cecilia-profile"
).strip()

MODO_EXECUCAO = os.getenv("MODO_EXECUCAO", "once").strip().lower()
SCHEDULER_ENABLED = _to_bool(os.getenv("SCHEDULER_ENABLED"), padrao=False)
HORARIOS_AGENDADOS = _to_lista(os.getenv("HORARIOS_AGENDADOS"), padrao=["17:00"])

DESTINATARIO_PADRAO = os.getenv("DESTINATARIO_PADRAO", "aluno_teste").strip()
SIMULAR_ENVIO = _to_bool(os.getenv("SIMULAR_ENVIO"), padrao=True)

LOG_DIR = os.getenv("LOG_DIR", "logs").strip()
EXPORT_DIR = os.getenv("EXPORT_DIR", "exports").strip()


def modo_scheduler_ativo() -> bool:
    """Indica se a execucao deve ocorrer em modo scheduler."""
    return SCHEDULER_ENABLED or MODO_EXECUCAO == "scheduler"


def validar_configuracao() -> None:
    """Valida configuracoes essenciais para scraping e execucao."""
    faltando: list[str] = []

    if not MODO_SIMULADO:
        if not PORTAL_URL:
            faltando.append("PORTAL_URL")
        if not PORTAL_USER:
            faltando.append("PORTAL_USER")
        if not PORTAL_PASSWORD:
            faltando.append("PORTAL_PASSWORD")

    if TIMEOUT <= 0:
        raise ValueError("TIMEOUT deve ser maior que zero.")

    if MODO_EXECUCAO not in {"once", "scheduler"}:
        raise ValueError("MODO_EXECUCAO deve ser 'once' ou 'scheduler'.")

    if faltando and not MODO_SIMULADO:
        raise ValueError(f"Configuracao incompleta no .env. Preencha: {', '.join(faltando)}.")
