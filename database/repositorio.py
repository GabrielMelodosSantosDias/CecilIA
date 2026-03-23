"""Persistencia principal em SQLite para snapshots e historico."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path


class RepositorioAcademico:
    """Repositorio SQLite para estado academico e historico operacional."""

    def __init__(self, caminho_banco: str = "database/cecilia.db") -> None:
        self.caminho_banco = Path(caminho_banco)
        self.caminho_banco.parent.mkdir(parents=True, exist_ok=True)
        self._inicializar_schema()

    def _inicializar_schema(self) -> None:
        with sqlite3.connect(self.caminho_banco) as conexao:
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS snapshots (
                    tipo TEXT PRIMARY KEY,
                    dados_json TEXT NOT NULL,
                    atualizado_em TEXT NOT NULL
                )
                """
            )
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS historico_execucoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    registrado_em TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conexao.commit()

    def _carregar_snapshot(self, tipo: str) -> list[dict]:
        with sqlite3.connect(self.caminho_banco) as conexao:
            linha = conexao.execute(
                "SELECT dados_json FROM snapshots WHERE tipo = ?",
                (tipo,),
            ).fetchone()

        if not linha:
            return []
        try:
            return json.loads(linha[0])
        except Exception:
            return []

    def _salvar_snapshot(self, tipo: str, dados: list[dict]) -> None:
        agora = datetime.now().isoformat(timespec="seconds")
        dados_json = json.dumps(dados, ensure_ascii=False)
        with sqlite3.connect(self.caminho_banco) as conexao:
            conexao.execute(
                """
                INSERT INTO snapshots (tipo, dados_json, atualizado_em)
                VALUES (?, ?, ?)
                ON CONFLICT(tipo) DO UPDATE SET
                    dados_json = excluded.dados_json,
                    atualizado_em = excluded.atualizado_em
                """,
                (tipo, dados_json, agora),
            )
            conexao.commit()

    def carregar_grade(self) -> list[dict]:
        return self._carregar_snapshot("grade")

    def salvar_grade(self, aulas: list[dict]) -> None:
        self._salvar_snapshot("grade", aulas)

    def carregar_provas(self) -> list[dict]:
        return self._carregar_snapshot("provas")

    def salvar_provas(self, provas: list[dict]) -> None:
        self._salvar_snapshot("provas", provas)

    def carregar_avisos(self) -> list[dict]:
        return self._carregar_snapshot("avisos")

    def salvar_avisos(self, avisos: list[dict]) -> None:
        self._salvar_snapshot("avisos", avisos)

    def registrar_execucao(self, payload: dict) -> None:
        item = {
            "registrado_em": datetime.now().isoformat(timespec="seconds"),
            **payload,
        }
        with sqlite3.connect(self.caminho_banco) as conexao:
            conexao.execute(
                "INSERT INTO historico_execucoes (registrado_em, payload_json) VALUES (?, ?)",
                (
                    item["registrado_em"],
                    json.dumps(item, ensure_ascii=False),
                ),
            )
            conexao.commit()

    def listar_execucoes(self, limite: int = 50) -> list[dict]:
        with sqlite3.connect(self.caminho_banco) as conexao:
            linhas = conexao.execute(
                """
                SELECT payload_json
                FROM historico_execucoes
                ORDER BY id DESC
                LIMIT ?
                """,
                (max(limite, 1),),
            ).fetchall()
        saida: list[dict] = []
        for (payload_json,) in linhas:
            try:
                saida.append(json.loads(payload_json))
            except Exception:
                continue
        return saida
