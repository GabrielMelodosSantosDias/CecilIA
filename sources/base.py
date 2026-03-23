"""Contratos de fonte de dados para a CecilIA."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass(slots=True)
class ContextoAcademico:
    """Estrutura padrao de dados academicos para processamento."""

    data_referencia: date
    aulas: list[dict[str, str]]
    provas: list[dict[str, str]]
    avisos: list[dict[str, str]]

    def para_dict(self) -> dict:
        return {
            "data_referencia": self.data_referencia,
            "aulas": self.aulas,
            "provas": self.provas,
            "avisos": self.avisos,
        }


class FonteDados(Protocol):
    """Contrato da camada de coleta de dados."""

    nome: str

    def carregar_contexto(
        self, data_referencia: date, versao_mock: str = "atual"
    ) -> ContextoAcademico:
        """Carrega contexto academico completo para a data de referencia."""
