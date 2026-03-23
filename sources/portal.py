"""Fonte de dados real via portal academico (modo futuro)."""

from __future__ import annotations

import logging
from datetime import date

from config import PORTAL_COLETAR_TODOS_CURSOS, PORTAL_CURSOS_ALVO
from scraper.avisos import coletar_avisos
from scraper.cursos import filtrar_cursos_alvo, listar_cursos_disponiveis, selecionar_curso
from scraper.driver import criar_driver
from scraper.grade import coletar_grade
from scraper.login import fazer_login
from scraper.provas import coletar_provas
from sources.base import ContextoAcademico, FonteDados


class FonteDadosPortal(FonteDados):
    """Fonte de dados com scraping no portal real."""

    nome = "portal"

    @staticmethod
    def _anexar_curso(registros: list[dict[str, str]], curso: str) -> list[dict[str, str]]:
        if not curso:
            return registros

        enriquecidos: list[dict[str, str]] = []
        for item in registros:
            novo = dict(item)
            novo["curso"] = curso
            enriquecidos.append(novo)
        return enriquecidos

    @staticmethod
    def _deduplicar(registros: list[dict[str, str]]) -> list[dict[str, str]]:
        vistos: set[tuple[str, ...]] = set()
        unicos: list[dict[str, str]] = []

        for item in registros:
            chave = (
                (item.get("curso") or "").strip().lower(),
                (item.get("data") or "").strip().lower(),
                (item.get("hora_inicio") or "").strip().lower(),
                (item.get("hora_fim") or "").strip().lower(),
                (item.get("disciplina") or item.get("titulo") or item.get("descricao") or "")
                .strip()
                .lower(),
                (item.get("sala") or "").strip().lower(),
            )
            if chave in vistos:
                continue
            vistos.add(chave)
            unicos.append(item)

        return unicos

    def _coletar_curso_atual(self, driver, data_referencia: date, curso: str) -> ContextoAcademico:
        aulas = self._anexar_curso(coletar_grade(driver, data_referencia), curso)
        provas = self._anexar_curso(coletar_provas(driver), curso)
        avisos = self._anexar_curso(coletar_avisos(driver), curso)
        return ContextoAcademico(
            data_referencia=data_referencia,
            aulas=aulas,
            provas=provas,
            avisos=avisos,
        )

    def carregar_contexto(
        self, data_referencia: date, versao_mock: str = "atual"
    ) -> ContextoAcademico:
        del versao_mock
        driver = criar_driver()
        try:
            fazer_login(driver)
            contexto_base = self._coletar_curso_atual(driver, data_referencia, curso="Curso Atual")

            if not PORTAL_COLETAR_TODOS_CURSOS:
                return contexto_base

            cursos = listar_cursos_disponiveis(driver)
            cursos = filtrar_cursos_alvo(cursos, PORTAL_CURSOS_ALVO)
            if not cursos:
                logging.info("Nenhum curso adicional encontrado. Mantendo apenas curso atual.")
                return contexto_base

            aulas_total = list(contexto_base.aulas)
            provas_total = list(contexto_base.provas)
            avisos_total = list(contexto_base.avisos)

            for curso in cursos:
                if not selecionar_curso(driver, curso):
                    logging.warning("Nao foi possivel alternar para o curso: %s", curso)
                    continue

                logging.info("Coletando dados do curso: %s", curso)
                contexto_curso = self._coletar_curso_atual(driver, data_referencia, curso=curso)
                aulas_total.extend(contexto_curso.aulas)
                provas_total.extend(contexto_curso.provas)
                avisos_total.extend(contexto_curso.avisos)

            return ContextoAcademico(
                data_referencia=data_referencia,
                aulas=self._deduplicar(aulas_total),
                provas=self._deduplicar(provas_total),
                avisos=self._deduplicar(avisos_total),
            )
        finally:
            driver.quit()
