"""Comparacao de mudancas entre estados academicos."""

from __future__ import annotations

from core.normalizacao import normalizar_aula


def _chave_fixa(aula: dict[str, str]) -> str:
    """Chave de identificacao de aula (sem sala)."""
    return "|".join(
        [
            (aula.get("data") or "").lower(),
            (aula.get("hora_inicio") or "").lower(),
            (aula.get("hora_fim") or "").lower(),
            (aula.get("disciplina") or "").lower(),
        ]
    )


def _chave_base_disciplina(aula: dict[str, str]) -> str:
    """Chave por data + disciplina para detectar troca de horario."""
    return "|".join(
        [
            (aula.get("data") or "").lower(),
            (aula.get("disciplina") or "").lower(),
        ]
    )


def detectar_mudancas_grade(
    aulas_antigas: list[dict], aulas_novas: list[dict]
) -> dict[str, list[dict]]:
    """Compara grade antiga e nova detectando insercoes, remocoes e alteracoes."""
    antigas = [normalizar_aula(item) for item in aulas_antigas]
    novas = [normalizar_aula(item) for item in aulas_novas]

    mapa_antigo = {_chave_fixa(aula): aula for aula in antigas}
    mapa_novo = {_chave_fixa(aula): aula for aula in novas}

    chaves_antigas = set(mapa_antigo.keys())
    chaves_novas = set(mapa_novo.keys())

    novas_aulas = [mapa_novo[chave] for chave in sorted(chaves_novas - chaves_antigas)]
    aulas_removidas = [mapa_antigo[chave] for chave in sorted(chaves_antigas - chaves_novas)]

    alteracoes_sala: list[dict] = []
    for chave in sorted(chaves_antigas & chaves_novas):
        antiga = mapa_antigo[chave]
        nova = mapa_novo[chave]
        sala_antiga = (antiga.get("sala") or "").strip().lower()
        sala_nova = (nova.get("sala") or "").strip().lower()
        if (
            sala_antiga
            and sala_nova
            and sala_antiga != sala_nova
            and sala_antiga != "não informada"
            and sala_nova != "não informada"
        ):
            alteracoes_sala.append(
                {
                    "tipo": "mudanca_sala",
                    "antes": antiga,
                    "depois": nova,
                }
            )

    # Detecta mudanca de horario quando disciplina/data permanece, mas horario mudou.
    antigos_por_base: dict[str, list[dict]] = {}
    novos_por_base: dict[str, list[dict]] = {}

    for aula in antigas:
        antigos_por_base.setdefault(_chave_base_disciplina(aula), []).append(aula)
    for aula in novas:
        novos_por_base.setdefault(_chave_base_disciplina(aula), []).append(aula)

    alteracoes_horario: list[dict] = []
    for base, lista_nova in novos_por_base.items():
        lista_antiga = antigos_por_base.get(base, [])
        if not lista_antiga:
            continue

        horarios_antigos = {(a.get("hora_inicio"), a.get("hora_fim")) for a in lista_antiga}
        horarios_novos = {(a.get("hora_inicio"), a.get("hora_fim")) for a in lista_nova}
        if horarios_antigos != horarios_novos:
            alteracoes_horario.append(
                {
                    "tipo": "mudanca_horario",
                    "disciplina": lista_nova[0].get("disciplina", ""),
                    "data": lista_nova[0].get("data", ""),
                    "antes": sorted(horarios_antigos),
                    "depois": sorted(horarios_novos),
                }
            )

    return {
        "novas_aulas": novas_aulas,
        "aulas_removidas": aulas_removidas,
        "alteracoes_sala": alteracoes_sala,
        "alteracoes_horario": alteracoes_horario,
    }
