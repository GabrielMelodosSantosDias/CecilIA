"""Utilitarios de logging estruturado da CecilIA."""

from __future__ import annotations

import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


class JsonFormatter(logging.Formatter):
    """Formatter em JSON para logs estruturados."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "nivel": record.levelname,
            "logger": record.name,
            "mensagem": record.getMessage(),
        }
        if record.exc_info:
            payload["erro"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


def configurar_logging(
    pasta_logs: str,
    nivel: str,
    usar_json: bool,
    max_bytes: int,
    backups: int,
) -> None:
    """Configura logging com rotacao em arquivo e saida no terminal."""
    Path(pasta_logs).mkdir(parents=True, exist_ok=True)
    caminho_log = Path(pasta_logs) / "cecilia.log"

    nivel_log = getattr(logging, (nivel or "INFO").upper(), logging.INFO)
    formato_texto = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    formatter = JsonFormatter() if usar_json else formato_texto

    arquivo = RotatingFileHandler(
        caminho_log,
        maxBytes=max(max_bytes, 1024),
        backupCount=max(backups, 1),
        encoding="utf-8",
    )
    arquivo.setFormatter(formatter)

    console = logging.StreamHandler()
    console.setFormatter(formatter if usar_json else formato_texto)

    logging.basicConfig(level=nivel_log, handlers=[arquivo, console], force=True)
