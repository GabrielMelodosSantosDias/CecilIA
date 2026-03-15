"""Camada de scraping da CecilIA."""

from scraper.avisos import coletar_avisos
from scraper.grade import coletar_grade
from scraper.provas import coletar_provas

__all__ = ["coletar_grade", "coletar_provas", "coletar_avisos"]
