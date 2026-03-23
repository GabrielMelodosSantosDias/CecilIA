"""Controle de duplicidade com janela temporal em SQLite."""

from __future__ import annotations

import hashlib
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path


class ControleEnvio:
    """Controla repeticao de mensagens por tipo, destino e janela de tempo."""

    def __init__(self, caminho_banco: str = "database/cecilia.db") -> None:
        self.caminho_banco = Path(caminho_banco)
        self.caminho_banco.parent.mkdir(parents=True, exist_ok=True)
        self._inicializar_schema()

    def _inicializar_schema(self) -> None:
        with sqlite3.connect(self.caminho_banco) as conexao:
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS controle_envio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    destinatario TEXT NOT NULL,
                    tipo_mensagem TEXT NOT NULL,
                    chave_logica TEXT NOT NULL,
                    hash_mensagem TEXT NOT NULL,
                    enviado_em TEXT NOT NULL
                )
                """
            )
            conexao.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_controle_envio_lookup
                ON controle_envio(destinatario, tipo_mensagem, hash_mensagem, enviado_em)
                """
            )

    @staticmethod
    def _hash_mensagem(mensagem: str) -> str:
        return hashlib.sha256((mensagem or "").encode("utf-8")).hexdigest()

    @staticmethod
    def _tipo_da_chave(chave: str) -> str:
        return (chave or "geral").split(":", 1)[0].strip().lower() or "geral"

    def ja_enviado(
        self,
        chave: str,
        mensagem: str,
        destinatario: str = "global",
        janela_minutos: int = 24 * 60,
    ) -> bool:
        """Verifica se mensagem identica ja foi enviada dentro da janela."""
        hash_mensagem = self._hash_mensagem(mensagem)
        tipo = self._tipo_da_chave(chave)
        destino = (destinatario or "global").strip().lower()
        limite = (datetime.now() - timedelta(minutes=max(janela_minutos, 1))).isoformat(
            timespec="seconds"
        )

        with sqlite3.connect(self.caminho_banco) as conexao:
            linha = conexao.execute(
                """
                SELECT 1
                FROM controle_envio
                WHERE destinatario = ?
                  AND tipo_mensagem = ?
                  AND hash_mensagem = ?
                  AND enviado_em >= ?
                LIMIT 1
                """,
                (destino, tipo, hash_mensagem, limite),
            ).fetchone()
        return bool(linha)

    def registrar_envio(
        self,
        chave: str,
        mensagem: str,
        destinatario: str = "global",
    ) -> None:
        """Registra envio efetivo da mensagem."""
        hash_mensagem = self._hash_mensagem(mensagem)
        tipo = self._tipo_da_chave(chave)
        destino = (destinatario or "global").strip().lower()
        agora = datetime.now().isoformat(timespec="seconds")

        with sqlite3.connect(self.caminho_banco) as conexao:
            conexao.execute(
                """
                INSERT INTO controle_envio (
                    destinatario,
                    tipo_mensagem,
                    chave_logica,
                    hash_mensagem,
                    enviado_em
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (destino, tipo, chave, hash_mensagem, agora),
            )
            conexao.commit()

    def limpar_registros_antigos(self, dias: int = 45) -> int:
        """Limpa historico antigo para manter o banco enxuto."""
        limite = (datetime.now() - timedelta(days=max(dias, 1))).isoformat(timespec="seconds")
        with sqlite3.connect(self.caminho_banco) as conexao:
            cursor = conexao.execute(
                "DELETE FROM controle_envio WHERE enviado_em < ?",
                (limite,),
            )
            conexao.commit()
            return cursor.rowcount
