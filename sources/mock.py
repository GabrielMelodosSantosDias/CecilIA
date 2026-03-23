"""Fonte de dados simulada para execucao local."""

from __future__ import annotations

from datetime import date

from scraper.avisos import coletar_avisos_simulados
from scraper.grade import coletar_grade_simulada
from scraper.provas import coletar_provas_simuladas
from sources.base import ContextoAcademico, FonteDados


class FonteDadosMock(FonteDados):
    """Fonte de dados baseada em cenarios simulados."""

    nome = "mock"

    def carregar_contexto(
        self, data_referencia: date, versao_mock: str = "atual"
    ) -> ContextoAcademico:
        return ContextoAcademico(
            data_referencia=data_referencia,
            aulas=coletar_grade_simulada(data_referencia, versao=versao_mock),
            provas=coletar_provas_simuladas(data_referencia),
            avisos=coletar_avisos_simulados(data_referencia),
        )
