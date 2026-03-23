"""Fontes de dados plugaveis da CecilIA."""

from sources.base import ContextoAcademico, FonteDados
from sources.factory import criar_fonte_dados

__all__ = ["ContextoAcademico", "FonteDados", "criar_fonte_dados"]
