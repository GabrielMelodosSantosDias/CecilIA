"""Persistencia local de estados e historico da CecilIA."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


class RepositorioAcademico:
    """Repositorio simples em JSON para snapshots e historico."""

    def __init__(self, pasta_base: str = "database") -> None:
        self.pasta = Path(pasta_base)
        self.pasta.mkdir(parents=True, exist_ok=True)

        self.arquivo_grade = self.pasta / "estado_grade.json"
        self.arquivo_provas = self.pasta / "estado_provas.json"
        self.arquivo_avisos = self.pasta / "estado_avisos.json"
        self.arquivo_historico = self.pasta / "historico_execucoes.jsonl"

    def _ler_json_lista(self, caminho: Path) -> list[dict]:
        if not caminho.exists():
            return []

        try:
            return json.loads(caminho.read_text(encoding="utf-8"))
        except Exception:
            return []

    def _escrever_json_lista(self, caminho: Path, dados: list[dict]) -> None:
        caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    def carregar_grade(self) -> list[dict]:
        return self._ler_json_lista(self.arquivo_grade)

    def salvar_grade(self, aulas: list[dict]) -> None:
        self._escrever_json_lista(self.arquivo_grade, aulas)

    def carregar_provas(self) -> list[dict]:
        return self._ler_json_lista(self.arquivo_provas)

    def salvar_provas(self, provas: list[dict]) -> None:
        self._escrever_json_lista(self.arquivo_provas, provas)

    def carregar_avisos(self) -> list[dict]:
        return self._ler_json_lista(self.arquivo_avisos)

    def salvar_avisos(self, avisos: list[dict]) -> None:
        self._escrever_json_lista(self.arquivo_avisos, avisos)

    def registrar_execucao(self, payload: dict) -> None:
        """Registra execucao em historico jsonl."""
        item = {
            "registrado_em": datetime.now().isoformat(timespec="seconds"),
            **payload,
        }
        with self.arquivo_historico.open("a", encoding="utf-8") as arquivo:
            arquivo.write(json.dumps(item, ensure_ascii=False) + "\n")
