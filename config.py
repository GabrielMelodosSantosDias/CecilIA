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
FONTE_DADOS = os.getenv("FONTE_DADOS", "mock" if MODO_SIMULADO else "portal").strip().lower()
PORTAL_COLETAR_TODOS_CURSOS = _to_bool(os.getenv("PORTAL_COLETAR_TODOS_CURSOS"), padrao=False)
PORTAL_CURSOS_ALVO = _to_lista(os.getenv("PORTAL_CURSOS_ALVO"), padrao=["*"])

HEADLESS = _to_bool(os.getenv("HEADLESS"), padrao=True)
TIMEOUT = _to_int(os.getenv("TIMEOUT"), padrao=30)
CHROME_USER_DATA_DIR = os.getenv("CHROME_USER_DATA_DIR", "").strip()
CHROME_PROFILE = os.getenv("CHROME_PROFILE", "").strip()
CHROME_FALLBACK_USER_DATA_DIR = os.getenv(
    "CHROME_FALLBACK_USER_DATA_DIR", ".chrome-cecilia-profile"
).strip()
CHROME_FALLBACK_USER_DATA_DIR_WHATSAPP = os.getenv(
    "CHROME_FALLBACK_USER_DATA_DIR_WHATSAPP", CHROME_FALLBACK_USER_DATA_DIR
).strip()

MODO_EXECUCAO = os.getenv("MODO_EXECUCAO", "once").strip().lower()
SCHEDULER_ENABLED = _to_bool(os.getenv("SCHEDULER_ENABLED"), padrao=False)
HORARIOS_AGENDADOS = _to_lista(os.getenv("HORARIOS_AGENDADOS"), padrao=["17:00"])
ENVIAR_ALERTAS_AGENDADOS = _to_bool(os.getenv("ENVIAR_ALERTAS_AGENDADOS"), padrao=False)

DESTINATARIO_PADRAO = os.getenv("DESTINATARIO_PADRAO", "aluno_teste").strip()
DESTINATARIOS_EXTRA = _to_lista(os.getenv("DESTINATARIOS_EXTRA"), padrao=[])
DESTINATARIOS_GRUPOS = _to_lista(os.getenv("DESTINATARIOS_GRUPOS"), padrao=[])
SIMULAR_ENVIO = _to_bool(os.getenv("SIMULAR_ENVIO"), padrao=True)
CANAL_SAIDA = os.getenv("CANAL_SAIDA", "terminal").strip().lower()
WHATSAPP_WEB_URL = os.getenv("WHATSAPP_WEB_URL", "https://web.whatsapp.com").strip()
WHATSAPP_TIMEOUT_LOGIN = _to_int(os.getenv("WHATSAPP_TIMEOUT_LOGIN"), padrao=180)

LOG_DIR = os.getenv("LOG_DIR", "logs").strip()
EXPORT_DIR = os.getenv("EXPORT_DIR", "exports").strip()
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").strip().upper()
LOG_JSON = _to_bool(os.getenv("LOG_JSON"), padrao=False)
LOG_MAX_BYTES = _to_int(os.getenv("LOG_MAX_BYTES"), padrao=1_048_576)
LOG_BACKUP_COUNT = _to_int(os.getenv("LOG_BACKUP_COUNT"), padrao=5)

BANCO_DADOS_PATH = os.getenv("BANCO_DADOS_PATH", "database/cecilia.db").strip()


def modo_scheduler_ativo() -> bool:
    """Indica se a execucao deve ocorrer em modo scheduler."""
    return SCHEDULER_ENABLED or MODO_EXECUCAO == "scheduler"


def validar_configuracao() -> None:
    """Valida configuracoes essenciais para scraping e execucao."""
    faltando: list[str] = []

    if FONTE_DADOS not in {"mock", "portal"}:
        raise ValueError("FONTE_DADOS deve ser 'mock' ou 'portal'.")

    if CANAL_SAIDA not in {"terminal", "whatsapp_stub", "whatsapp_web"}:
        raise ValueError("CANAL_SAIDA deve ser 'terminal', 'whatsapp_stub' ou 'whatsapp_web'.")

    if not MODO_SIMULADO and FONTE_DADOS == "portal":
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

    if LOG_LEVEL not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ValueError("LOG_LEVEL invalido. Use DEBUG, INFO, WARNING, ERROR ou CRITICAL.")

    if LOG_MAX_BYTES <= 0:
        raise ValueError("LOG_MAX_BYTES deve ser maior que zero.")

    if LOG_BACKUP_COUNT < 1:
        raise ValueError("LOG_BACKUP_COUNT deve ser maior ou igual a 1.")

    if WHATSAPP_TIMEOUT_LOGIN <= 0:
        raise ValueError("WHATSAPP_TIMEOUT_LOGIN deve ser maior que zero.")

    if CANAL_SAIDA == "whatsapp_web" and not SIMULAR_ENVIO and HEADLESS:
        raise ValueError("Para envio real no WhatsApp Web, use HEADLESS=false.")

    if faltando and not MODO_SIMULADO:
        raise ValueError(f"Configuracao incompleta no .env. Preencha: {', '.join(faltando)}.")
