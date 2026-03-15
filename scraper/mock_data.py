"""Dados simulados para execucao local da CecilIA."""

from __future__ import annotations

from datetime import date, datetime, timedelta


def _resolver_data(valor: date | datetime | str | None) -> date:
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if isinstance(valor, str) and valor.strip():
        return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
    return datetime.now().date()


def _data_ref(referencia: date, deslocamento: int) -> str:
    return (referencia + timedelta(days=deslocamento)).strftime("%d/%m/%Y")


def obter_aulas_simuladas(
    data_referencia: date | datetime | str | None = None,
    versao: str = "atual",
) -> list[dict[str, str]]:
    """Retorna grade simulada da semana com cenarios reais de teste."""
    referencia = _resolver_data(data_referencia)
    versao_limpa = (versao or "atual").strip().lower()

    aulas_base = [
        {
            "data": _data_ref(referencia, 0),
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "FÍSICA APLICADA",
            "sala": "415 - SALA DE AULA - UNIV",
            "professor": "MARIO EDUARDO DE MATOS",
        },
        {
            "data": _data_ref(referencia, 0),
            "hora_inicio": "19:50",
            "hora_fim": "20:40",
            "disciplina": "FUNDAMENTOS DE MATEMÁTICA PARA ENGENHARIA",
            "sala": "520 - SALA DE AULA - UNIV / PC / EPSON",
            "professor": "CLARISSA ROSA VIEIRA DELLA JUSTINA",
        },
        {
            "data": _data_ref(referencia, 0),
            "hora_inicio": "20:50",
            "hora_fim": "21:40",
            "disciplina": "INTRODUÇÃO À COMPUTAÇÃO",
            "sala": "515 - LAB.ENGENHARIA",
            "professor": "LUIS FERNANDO POMPEO FERRARA",
        },
        # Conflito proposital: mesmo horario de "Introducao a Computacao".
        {
            "data": _data_ref(referencia, 0),
            "hora_inicio": "20:50",
            "hora_fim": "21:40",
            "disciplina": "PROJETO INTEGRADOR",
            "sala": "501 - SALA DE PROJETOS",
            "professor": "RENATA ALMEIDA SOUZA",
        },
        {
            "data": _data_ref(referencia, 2),
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "REPRESENTAÇÃO GRÁFICA E CAD",
            "sala": "410 - LAB.CAD",
            "professor": "MARCOS VINICIUS FREITAS",
        },
        {
            "data": _data_ref(referencia, 2),
            "hora_inicio": "19:50",
            "hora_fim": "20:40",
            "disciplina": "REPRESENTAÇÃO GRÁFICA E CAD",
            "sala": "410 - LAB.CAD",
            "professor": "MARCOS VINICIUS FREITAS",
        },
        {
            "data": _data_ref(referencia, 3),
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "PRINCÍPIOS DE ENGENHARIA ELETRÔNICA",
            "sala": "305 - LAB.ELETRÔNICA",
            "professor": "YURI SILVA CRUZ STORINO",
        },
        {
            "data": _data_ref(referencia, 4),
            "hora_inicio": "19:00",
            "hora_fim": "19:50",
            "disciplina": "FUNDAMENTOS MATEMÁTICOS",
            "sala": "420 - SALA DE AULA - UNIV",
            "professor": "CARLOS EDUARDO PEREIRA",
        },
    ]

    if versao_limpa == "anterior":
        # Alteracao de sala para detectar mudanca.
        aulas_base[0]["sala"] = "410 - SALA DE AULA - UNIV"
        # Alteracao de horario para detectar ajuste de grade.
        aulas_base[5]["hora_inicio"] = "20:50"
        aulas_base[5]["hora_fim"] = "21:40"
        # Aula removida na versao atual.
        aulas_base.append(
            {
                "data": _data_ref(referencia, 3),
                "hora_inicio": "21:40",
                "hora_fim": "22:30",
                "disciplina": "ATIVIDADE COMPLEMENTAR",
                "sala": "200 - AUDITÓRIO",
                "professor": "COORDENAÇÃO GERAL",
            }
        )

    return aulas_base


def obter_provas_simuladas(
    data_referencia: date | datetime | str | None = None,
) -> list[dict[str, str]]:
    """Retorna provas simuladas, incluindo avaliacao proxima."""
    referencia = _resolver_data(data_referencia)
    return [
        {
            "data": _data_ref(referencia, 3),
            "disciplina": "FÍSICA APLICADA",
            "descricao": f"P1 de Física Aplicada - {_data_ref(referencia, 3)}",
        },
        {
            "data": _data_ref(referencia, 8),
            "disciplina": "INTRODUÇÃO À COMPUTAÇÃO",
            "descricao": f"Trabalho prático de Introdução à Computação - {_data_ref(referencia, 8)}",
        },
    ]


def obter_avisos_simulados(
    data_referencia: date | datetime | str | None = None,
) -> list[dict[str, str]]:
    """Retorna avisos simulados do portal academico."""
    referencia = _resolver_data(data_referencia)
    return [
        {
            "data": _data_ref(referencia, 0),
            "titulo": "Extensão Curricular",
            "descricao": "Confira os detalhes sobre atividades de extensão obrigatórias.",
        },
        {
            "data": _data_ref(referencia, 1),
            "titulo": "Ajuste no Quadro de Horários",
            "descricao": "Houve atualização de sala para uma disciplina da semana.",
        },
    ]


def carregar_contexto_simulado(
    data_referencia: date | datetime | str | None = None,
    versao: str = "atual",
) -> dict[str, list[dict[str, str]] | date]:
    """Retorna contexto completo simulado para uso no fluxo principal."""
    referencia = _resolver_data(data_referencia)
    return {
        "data_referencia": referencia,
        "aulas": obter_aulas_simuladas(referencia, versao=versao),
        "provas": obter_provas_simuladas(referencia),
        "avisos": obter_avisos_simulados(referencia),
    }
