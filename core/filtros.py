"""Funcoes de filtro da camada de dominio da CecilIA."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from core.normalizacao import normalizar_aula, remover_acentos

MAPA_DIA_SEMANA = {
    0: "segunda",
    1: "terca",
    2: "quarta",
    3: "quinta",
    4: "sexta",
    5: "sabado",
    6: "domingo",
}


def _resolver_data(valor: str | date | datetime | None) -> date:
    """Converte entrada em data valida."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str) and valor.strip():
        return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
    return datetime.now().date()


def _normalizar_dia_semana(texto: str) -> str:
    """Normaliza nome de dia da semana para chave interna."""
    base = remover_acentos(texto or "").lower().replace("-feira", "")
    for dia in {"segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"}:
        if dia in base:
            return dia
    return ""


def filtrar_aulas_do_dia(
    aulas: list[dict], data_alvo: str | date | datetime | None
) -> list[dict[str, str]]:
    """Retorna apenas aulas cuja data seja igual ao dia consultado."""
    data_ref = _resolver_data(data_alvo)
    data_ref_str = data_ref.strftime("%d/%m/%Y")
    dia_ref = MAPA_DIA_SEMANA[data_ref.weekday()]

    aulas_normalizadas = [normalizar_aula(aula) for aula in aulas]

    por_data_exata = [
        aula for aula in aulas_normalizadas if (aula.get("data") or "") == data_ref_str
    ]
    if por_data_exata:
        return por_data_exata

    por_coluna_selecionada = [
        aula for aula in aulas_normalizadas if aula.get("coluna_selecionada") == "true"
    ]
    if por_coluna_selecionada:
        for aula in por_coluna_selecionada:
            aula["data"] = data_ref_str
        return por_coluna_selecionada

    por_dia_semana = [
        aula
        for aula in aulas_normalizadas
        if _normalizar_dia_semana(aula.get("dia_semana") or "") == dia_ref
    ]
    for aula in por_dia_semana:
        aula["data"] = data_ref_str

    return por_dia_semana


def filtrar_aulas_da_semana(
    aulas: list[dict], data_referencia: str | date | datetime | None = None
) -> list[dict[str, str]]:
    """Retorna aulas da semana da data de referencia."""
    data_ref = _resolver_data(data_referencia)
    inicio_semana = data_ref - timedelta(days=data_ref.weekday())
    fim_semana = inicio_semana + timedelta(days=6)

    resultado: list[dict[str, str]] = []
    for aula in [normalizar_aula(item) for item in aulas]:
        data_texto = (aula.get("data") or "").strip()
        if not data_texto:
            continue
        try:
            data_aula = datetime.strptime(data_texto, "%d/%m/%Y").date()
        except ValueError:
            continue

        if inicio_semana <= data_aula <= fim_semana:
            resultado.append(aula)

    return resultado
