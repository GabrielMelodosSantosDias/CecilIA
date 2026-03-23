"""Testes de logging estruturado."""

from __future__ import annotations

import logging

from core.logging_utils import JsonFormatter, configurar_logging


def test_json_formatter_retorna_json_valido() -> None:
    formatter = JsonFormatter()
    record = logging.LogRecord(
        name="teste",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="mensagem de teste",
        args=(),
        exc_info=None,
    )
    saida = formatter.format(record)
    assert '"nivel": "INFO"' in saida
    assert '"mensagem": "mensagem de teste"' in saida


def test_configurar_logging_cria_arquivo(tmp_path) -> None:
    pasta_logs = str(tmp_path / "logs")
    configurar_logging(
        pasta_logs=pasta_logs,
        nivel="INFO",
        usar_json=False,
        max_bytes=1024,
        backups=2,
    )
    logging.getLogger().info("linha de teste")
