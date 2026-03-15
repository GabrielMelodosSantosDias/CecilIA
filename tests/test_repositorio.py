"""Testes de persistencia local em JSON/JSONL."""

from __future__ import annotations

import json

from database.repositorio import RepositorioAcademico


def test_repositorio_salva_e_carrega_estados(tmp_path) -> None:
    repo = RepositorioAcademico(pasta_base=str(tmp_path))

    grade = [{"disciplina": "Fisica"}]
    provas = [{"descricao": "P1"}]
    avisos = [{"titulo": "Aviso importante"}]

    repo.salvar_grade(grade)
    repo.salvar_provas(provas)
    repo.salvar_avisos(avisos)

    assert repo.carregar_grade() == grade
    assert repo.carregar_provas() == provas
    assert repo.carregar_avisos() == avisos


def test_repositorio_registra_execucao_em_jsonl(tmp_path) -> None:
    repo = RepositorioAcademico(pasta_base=str(tmp_path))

    repo.registrar_execucao({"comando": "/hoje", "total_aulas": 2})

    linhas = repo.arquivo_historico.read_text(encoding="utf-8").splitlines()
    assert len(linhas) == 1

    item = json.loads(linhas[0])
    assert item["comando"] == "/hoje"
    assert item["total_aulas"] == 2
    assert "registrado_em" in item
