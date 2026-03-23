"""Testes do repositorio SQLite de snapshots e historico."""

from __future__ import annotations

from database.repositorio import RepositorioAcademico


def test_repositorio_salva_e_carrega_estados(tmp_path) -> None:
    repo = RepositorioAcademico(caminho_banco=str(tmp_path / "cecilia.db"))

    grade = [{"disciplina": "Fisica"}]
    provas = [{"descricao": "P1"}]
    avisos = [{"titulo": "Aviso importante"}]

    repo.salvar_grade(grade)
    repo.salvar_provas(provas)
    repo.salvar_avisos(avisos)

    assert repo.carregar_grade() == grade
    assert repo.carregar_provas() == provas
    assert repo.carregar_avisos() == avisos


def test_repositorio_registra_execucao_e_lista(tmp_path) -> None:
    repo = RepositorioAcademico(caminho_banco=str(tmp_path / "cecilia.db"))
    repo.registrar_execucao({"comando": "/hoje", "total_aulas": 2})
    repo.registrar_execucao({"comando": "/provas", "total_provas": 1})

    historico = repo.listar_execucoes(limite=10)
    assert len(historico) == 2
    assert historico[0]["comando"] == "/provas"
    assert historico[1]["comando"] == "/hoje"
    assert "registrado_em" in historico[0]
