"""Testes dos dataclasses de dominio."""

from __future__ import annotations

from database.modelos import Aula, Aviso, Prova


def test_modelo_aula_para_dict() -> None:
    aula = Aula(
        data="15/03/2026",
        hora_inicio="19:00",
        hora_fim="19:50",
        disciplina="Fisica Aplicada",
        sala="415",
        professor="Mario",
    )
    assert aula.para_dict()["disciplina"] == "Fisica Aplicada"


def test_modelo_prova_para_dict() -> None:
    prova = Prova(data="20/03/2026", disciplina="Calculo", descricao="P1")
    assert prova.para_dict()["descricao"] == "P1"


def test_modelo_aviso_para_dict() -> None:
    aviso = Aviso(data="16/03/2026", titulo="Comunicado", descricao="Sem aula")
    assert aviso.para_dict()["titulo"] == "Comunicado"
