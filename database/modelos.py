"""Modelos de dados da CecilIA."""

from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class Aula:
    data: str
    hora_inicio: str
    hora_fim: str
    disciplina: str
    sala: str
    professor: str

    def para_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass
class Prova:
    data: str
    disciplina: str
    descricao: str

    def para_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass
class Aviso:
    data: str
    titulo: str
    descricao: str

    def para_dict(self) -> dict[str, str]:
        return asdict(self)
