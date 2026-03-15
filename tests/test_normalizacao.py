"""Testes de normalizacao textual."""

from __future__ import annotations

from core.normalizacao import (
    normalizar_disciplina,
    normalizar_nome_pessoa,
    normalizar_sala,
    remover_acentos,
)


def _sem_acentos(texto: str) -> str:
    return remover_acentos(texto).lower()


def test_normalizar_disciplina_caixa_alta() -> None:
    disciplina = normalizar_disciplina("FISICA APLICADA")
    assert _sem_acentos(disciplina) == "fisica aplicada"


def test_normalizar_nome_pessoa_caixa_alta() -> None:
    nome = normalizar_nome_pessoa("MARIO EDUARDO DE MATOS")
    assert _sem_acentos(nome) == "mario eduardo de matos"


def test_normalizar_sala_melhora_legibilidade() -> None:
    sala = normalizar_sala("515 - LAB.ENGENHARIA")
    assert _sem_acentos(sala) == "515 - lab. engenharia"
