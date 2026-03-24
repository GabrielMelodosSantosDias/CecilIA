"""Coleta da grade academica no portal."""

from __future__ import annotations

from datetime import date, datetime, timedelta
import logging
import re

from core.normalizacao import normalizar_aula
from scraper.mock_data import obter_aulas_simuladas
from scraper.horarios import (
    abrir_quadro_horarios,
    coletar_horarios,
    deduplicar_horarios,
    normalizar_horarios,
)

MAPA_DIA = {
    "segunda": 0,
    "terca": 1,
    "quarta": 2,
    "quinta": 3,
    "sexta": 4,
    "sabado": 5,
    "domingo": 6,
}


def _extrair_data_unica(texto: str) -> str:
    """Retorna data unica do texto, quando existir apenas uma."""
    datas = re.findall(r"\b\d{2}/\d{2}/\d{4}\b", texto or "")
    if len(datas) == 1:
        return datas[0]
    return ""


def _data_da_semana(dia_semana: str, referencia: date) -> str:
    """Converte dia da semana para data da semana atual."""
    indice = MAPA_DIA.get((dia_semana or "").strip().lower())
    if indice is None:
        return ""

    inicio_semana = referencia - timedelta(days=referencia.weekday())
    return (inicio_semana + timedelta(days=indice)).strftime("%d/%m/%Y")


def _adaptar_aula_bruta(aula: dict, data_referencia: date) -> dict[str, str]:
    """Adapta estrutura bruta do scraper para estrutura de dominio."""
    item = normalizar_aula(aula)

    data = item.get("data") or _extrair_data_unica(item.get("data_horario") or "")
    if not data:
        data = _data_da_semana(item.get("dia_semana") or "", data_referencia)
    if not data and item.get("coluna_selecionada") == "true":
        data = data_referencia.strftime("%d/%m/%Y")

    item["data"] = data
    return item


def _aula_valida(item: dict[str, str]) -> bool:
    """Descarta registros incompletos que nao representam aula real."""
    disciplina = (item.get("disciplina") or "").strip().lower()
    data = (item.get("data") or "").strip()
    hora_inicio = (item.get("hora_inicio") or "").strip()
    hora_fim = (item.get("hora_fim") or "").strip()

    if not disciplina or disciplina == "disciplina não informada":
        return False
    if not data:
        return False
    if not hora_inicio and not hora_fim:
        return False
    return True


def coletar_grade(driver, data_referencia: date | None = None) -> list[dict[str, str]]:
    """Coleta grade completa e retorna eventos normalizados."""
    referencia = data_referencia or datetime.now().date()
    if driver is None:
        return coletar_grade_simulada(referencia, versao="atual")

    abrir_quadro_horarios(driver)
    horarios = coletar_horarios(driver)
    horarios = normalizar_horarios(horarios)
    horarios = deduplicar_horarios(horarios)
    adaptadas = [_adaptar_aula_bruta(aula, referencia) for aula in horarios]
    validas = [aula for aula in adaptadas if _aula_valida(aula)]

    descartadas = len(adaptadas) - len(validas)
    if descartadas > 0:
        logging.info(
            "Registros descartados na grade por incompletude | total=%s",
            descartadas,
        )

    return validas


def coletar_grade_simulada(
    data_referencia: date | None = None,
    versao: str = "atual",
) -> list[dict[str, str]]:
    """Coleta grade em modo simulado (sem acesso ao portal real)."""
    referencia = data_referencia or datetime.now().date()
    return [normalizar_aula(aula) for aula in obter_aulas_simuladas(referencia, versao=versao)]
