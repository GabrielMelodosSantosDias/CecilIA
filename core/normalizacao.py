"""Funcoes de normalizacao textual e estrutural da CecilIA."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

PALAVRAS_MINUSCULAS = {
    "a",
    "as",
    "ao",
    "aos",
    "com",
    "da",
    "das",
    "de",
    "do",
    "dos",
    "e",
    "em",
    "na",
    "nas",
    "no",
    "nos",
    "para",
    "por",
    "della",
    "del",
}

SIGLAS_FIXAS = {"CAD", "EAD", "MEC", "PC", "TI", "UNIV", "AVA", "EPSON", "LAB"}


def remover_acentos(texto: str) -> str:
    """Remove acentos para comparacoes internas."""
    texto_nfkd = unicodedata.normalize("NFKD", texto or "")
    return "".join(ch for ch in texto_nfkd if not unicodedata.combining(ch))


def normalizar_espacos(texto: str) -> str:
    """Remove espacos repetidos."""
    return re.sub(r"\s+", " ", texto or "").strip()


def normalizar_texto_titulo(texto: str) -> str:
    """Converte textos em caixa alta para leitura mais humana."""
    bruto = normalizar_espacos((texto or "").replace("LAB.", "LAB. "))
    bruto = normalizar_espacos(bruto.replace("/", " / ").replace("-", " - "))
    if not bruto:
        return ""

    tokens = bruto.split(" ")
    saida: list[str] = []

    for indice, token in enumerate(tokens):
        if token in {"-", "/", "|"}:
            saida.append(token)
            continue

        token_sem_ponto = token.replace(".", "")
        token_sigla = token_sem_ponto.upper()
        token_chave = remover_acentos(token_sem_ponto).lower()

        if token_sigla in SIGLAS_FIXAS:
            novo = token_sigla + ("." if token.endswith(".") else "")
            saida.append(novo)
            continue

        if token_chave in PALAVRAS_MINUSCULAS and indice > 0:
            saida.append(token.lower())
            continue

        saida.append(token[:1].upper() + token[1:].lower())

    return normalizar_espacos(" ".join(saida))


def normalizar_nome_pessoa(nome: str) -> str:
    """Normaliza nome de docente/aluno para exibicao."""
    texto = normalizar_texto_titulo(nome)
    return texto or "Não informado"


def normalizar_disciplina(disciplina: str) -> str:
    """Normaliza nome da disciplina para exibicao."""
    texto = normalizar_texto_titulo(disciplina)
    return texto or "Disciplina não informada"


def normalizar_sala(texto: str) -> str:
    """Normaliza representacao de sala para leitura amigavel."""
    sala = normalizar_texto_titulo(texto)
    if not sala:
        return "Não informada"
    sala = sala.replace("Lab. De", "Lab. de")
    sala = sala.replace("Sala De Aula", "Sala de Aula")
    return normalizar_espacos(sala)


def extrair_hora_inicio_fim(horario: str) -> tuple[str, str]:
    """Extrai hora inicial e final de textos como '19:00 - 19:50'."""
    texto = (horario or "").replace("às", "-").replace("as", "-")
    match = re.search(r"(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})", texto)
    if match:
        return match.group(1), match.group(2)

    unico = re.search(r"(\d{2}:\d{2})", texto)
    if unico:
        return unico.group(1), ""

    return "", ""


def normalizar_aula(aula: dict[str, Any]) -> dict[str, str]:
    """Converte diferentes estruturas de aula para formato padrao da CecilIA."""
    item = dict(aula)

    disciplina = item.get("disciplina") or item.get("materia") or ""
    sala = item.get("sala") or ""
    professor = item.get("professor") or item.get("docente") or ""

    hora_inicio = (item.get("hora_inicio") or "").strip()
    hora_fim = (item.get("hora_fim") or "").strip()
    horario = (item.get("horario") or "").strip()

    if not hora_inicio or not hora_fim:
        inicio_extraido, fim_extraido = extrair_hora_inicio_fim(horario)
        hora_inicio = hora_inicio or inicio_extraido
        hora_fim = hora_fim or fim_extraido

    if not horario and hora_inicio and hora_fim:
        horario = f"{hora_inicio} - {hora_fim}"

    return {
        "data": (item.get("data") or "").strip(),
        "hora_inicio": hora_inicio,
        "hora_fim": hora_fim,
        "horario": horario,
        "disciplina": normalizar_disciplina(disciplina),
        "sala": normalizar_sala(sala),
        "professor": normalizar_nome_pessoa(professor),
        "dia_semana": (item.get("dia_semana") or "").strip().lower(),
        "coluna_selecionada": str(item.get("coluna_selecionada") or "false").strip().lower(),
        "periodo": (item.get("periodo") or "").strip(),
        "data_horario": (item.get("data_horario") or "").strip(),
        "predio": (item.get("predio") or "").strip(),
        "bloco": (item.get("bloco") or "").strip(),
    }
