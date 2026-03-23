"""Factory de fontes de dados da CecilIA."""

from __future__ import annotations

from sources.base import FonteDados
from sources.mock import FonteDadosMock
from sources.portal import FonteDadosPortal


def criar_fonte_dados(tipo: str) -> FonteDados:
    """Cria fonte de dados conforme configuracao."""
    tipo_limpo = (tipo or "").strip().lower()
    if tipo_limpo == "mock":
        return FonteDadosMock()
    if tipo_limpo == "portal":
        return FonteDadosPortal()
    raise ValueError(f"Fonte de dados nao suportada: {tipo}")
