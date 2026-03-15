"""Templates de comunicacao elegante da CecilIA."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from core.normalizacao import normalizar_aula
from core.ordenacao import ordenar_aulas_por_horario


def _resolver_data(valor: str | date | datetime | None) -> date:
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str) and valor.strip():
        return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
    return datetime.now().date()


def _marcador(indice: int) -> str:
    mapa = {
        1: "1️⃣",
        2: "2️⃣",
        3: "3️⃣",
        4: "4️⃣",
        5: "5️⃣",
        6: "6️⃣",
        7: "7️⃣",
        8: "8️⃣",
        9: "9️⃣",
    }
    return mapa.get(indice, "•")


def gerar_resumo_do_dia(aulas: list[dict]) -> dict[str, str | int]:
    """Retorna indicadores do resumo diario."""
    ordenadas = ordenar_aulas_por_horario([normalizar_aula(aula) for aula in aulas])
    if not ordenadas:
        return {"quantidade": 0, "primeira_aula": "", "ultima_aula": ""}

    return {
        "quantidade": len(ordenadas),
        "primeira_aula": ordenadas[0].get("hora_inicio") or "",
        "ultima_aula": ordenadas[-1].get("hora_fim") or "",
    }


def template_resumo_do_dia(
    aulas: list[dict], data_alvo: str | date | datetime | None = None
) -> str:
    """Template principal da agenda diaria."""
    data_ref = _resolver_data(data_alvo)
    data_texto = data_ref.strftime("%d/%m/%Y")
    ordenadas = ordenar_aulas_por_horario([normalizar_aula(aula) for aula in aulas])

    if not ordenadas:
        return template_sem_aulas(data_ref)

    linhas = [
        "📚 *CecilIA | Agenda de hoje*",
        f"📅 {data_texto}",
        "",
        "Olá! Separei suas aulas de hoje para facilitar sua organização.",
        "",
    ]

    for indice, aula in enumerate(ordenadas, start=1):
        linhas.append(
            f"{_marcador(indice)} *{aula.get('hora_inicio', '-')} – {aula.get('hora_fim', '-')}*"
        )
        linhas.append(f"{aula.get('disciplina', 'Disciplina não informada')}")
        linhas.append(f"📍 Sala: {aula.get('sala', 'Não informada')}")
        linhas.append(f"👨‍🏫 Docente: {aula.get('professor', 'Não informado')}")
        if indice < len(ordenadas):
            linhas.append("")

    resumo = gerar_resumo_do_dia(ordenadas)
    linhas.extend(
        [
            "",
            f"✅ Total de compromissos: {resumo['quantidade']}",
            f"⏰ Primeira aula: {resumo['primeira_aula'] or '-'} | Última aula: {resumo['ultima_aula'] or '-'}",
            "",
            "Tenha uma ótima noite de estudos ✨",
        ]
    )
    return "\n".join(linhas)


def template_sem_aulas(data_alvo: str | date | datetime | None = None) -> str:
    """Template para dia sem aulas."""
    data_ref = _resolver_data(data_alvo)
    return "\n".join(
        [
            "📚 *CecilIA | Agenda de hoje*",
            f"📅 {data_ref.strftime('%d/%m/%Y')}",
            "",
            "Olá! Hoje não encontrei aulas programadas para você ✅",
            "Que seu dia siga leve, organizado e produtivo.",
        ]
    )


def template_proxima_aula(aula: dict | None) -> str:
    """Template da proxima aula."""
    if not aula:
        return "\n".join(
            [
                "⏰ *CecilIA | Próxima aula*",
                "No momento, não há aulas futuras cadastradas para hoje.",
            ]
        )

    item = normalizar_aula(aula)
    return "\n".join(
        [
            "⏰ *CecilIA | Próxima aula*",
            "",
            f"*{item.get('hora_inicio', '-')} – {item.get('hora_fim', '-')}*",
            f"📚 {item.get('disciplina', 'Disciplina não informada')}",
            f"📍 Sala: {item.get('sala', 'Não informada')}",
            f"👨‍🏫 Docente: {item.get('professor', 'Não informado')}",
        ]
    )


def template_semana_academica(
    aulas_semana: list[dict], data_referencia: str | date | datetime | None = None
) -> str:
    """Template de resumo semanal."""
    data_ref = _resolver_data(data_referencia)
    inicio = data_ref - timedelta(days=data_ref.weekday())
    fim = inicio + timedelta(days=6)

    if not aulas_semana:
        return "\n".join(
            [
                "📚 *CecilIA | Semana acadêmica*",
                f"Período: {inicio.strftime('%d/%m')} a {fim.strftime('%d/%m')}",
                "",
                "Nenhum compromisso acadêmico encontrado na semana.",
            ]
        )

    ordenadas = sorted(
        [normalizar_aula(aula) for aula in aulas_semana],
        key=lambda item: ((item.get("data") or ""), (item.get("hora_inicio") or "99:99")),
    )
    linhas = [
        "📚 *CecilIA | Semana acadêmica*",
        f"Período: {inicio.strftime('%d/%m')} a {fim.strftime('%d/%m')}",
        "",
    ]
    for aula in ordenadas:
        linhas.append(
            f"• {aula.get('data', '--/--/----')} | {aula.get('hora_inicio', '--:--')} – {aula.get('hora_fim', '--:--')} | {aula.get('disciplina', '-')}"
        )
    return "\n".join(linhas)


def template_erro_consulta() -> str:
    """Template elegante para falha de consulta."""
    return "\n".join(
        [
            "⚠️ *CecilIA*",
            "Não consegui consultar os dados neste momento.",
            "Tente novamente em alguns minutos.",
        ]
    )


def template_alteracao_detectada(mudancas: dict) -> str:
    """Template para alteracoes detectadas entre coletas."""
    novas = mudancas.get("novas_aulas", [])
    removidas = mudancas.get("aulas_removidas", [])
    alteracoes_sala = mudancas.get("alteracoes_sala", [])
    alteracoes_horario = mudancas.get("alteracoes_horario", [])

    if not any([novas, removidas, alteracoes_sala, alteracoes_horario]):
        return "✅ *CecilIA*\nNenhuma alteração acadêmica detectada."

    linhas = ["⚠️ *CecilIA | Alterações detectadas*"]
    if novas:
        linhas.append(f"• Novas aulas: {len(novas)}")
    if removidas:
        linhas.append(f"• Aulas removidas: {len(removidas)}")
    if alteracoes_sala:
        linhas.append(f"• Mudanças de sala: {len(alteracoes_sala)}")
    if alteracoes_horario:
        linhas.append(f"• Mudanças de horário: {len(alteracoes_horario)}")
    return "\n".join(linhas)


def template_conflito_grade(conflitos: list[dict]) -> str:
    """Template para conflito de horario na grade."""
    if not conflitos:
        return "✅ *CecilIA*\nNenhum conflito de horário detectado."

    linhas = ["⚠️ *CecilIA | Conflito de horário detectado*", ""]
    for conflito in conflitos:
        aula_1 = conflito.get("aula_1", {})
        aula_2 = conflito.get("aula_2", {})
        linhas.append(
            f"• {aula_1.get('disciplina', '-')} ({aula_1.get('hora_inicio', '--:--')}–{aula_1.get('hora_fim', '--:--')}) "
            f"x {aula_2.get('disciplina', '-')} ({aula_2.get('hora_inicio', '--:--')}–{aula_2.get('hora_fim', '--:--')})"
        )
    return "\n".join(linhas)
