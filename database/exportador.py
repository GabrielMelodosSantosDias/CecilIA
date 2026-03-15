"""Exportacao de dados coletados para JSON e CSV."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path


def _limpar_nome_arquivo(texto: str) -> str:
    """Transforma texto em nome de arquivo seguro."""
    return "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in texto)


def exportar_execucao(
    horarios: list[dict[str, str]],
    mensagens: list[str],
    diretorio_base: str = "exports",
) -> dict[str, str]:
    """Exporta dados da execucao atual para JSON e CSV."""
    agora = datetime.now()
    data = agora.strftime("%Y-%m-%d")
    hora = agora.strftime("%H%M%S")

    pasta = Path(diretorio_base) / data
    pasta.mkdir(parents=True, exist_ok=True)

    prefixo = _limpar_nome_arquivo(f"coleta_{hora}")

    caminho_json = pasta / f"{prefixo}.json"
    caminho_horarios_csv = pasta / f"{prefixo}_horarios.csv"
    caminho_mensagens_csv = pasta / f"{prefixo}_mensagens.csv"

    payload = {
        "gerado_em": agora.isoformat(timespec="seconds"),
        "total_horarios": len(horarios),
        "total_mensagens": len(mensagens),
        "horarios": horarios,
        "mensagens": mensagens,
    }

    caminho_json.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with caminho_horarios_csv.open("w", newline="", encoding="utf-8") as arquivo_csv:
        campos = [
            "data",
            "dia_semana",
            "hora_inicio",
            "hora_fim",
            "disciplina",
            "periodo",
            "horario",
            "data_horario",
            "predio",
            "bloco",
            "sala",
            "professor",
        ]
        escritor = csv.DictWriter(arquivo_csv, fieldnames=campos)
        escritor.writeheader()
        for aula in horarios:
            escritor.writerow({campo: aula.get(campo, "") for campo in campos})

    with caminho_mensagens_csv.open("w", newline="", encoding="utf-8") as arquivo_csv:
        escritor = csv.writer(arquivo_csv)
        escritor.writerow(["mensagem"])
        for mensagem in mensagens:
            escritor.writerow([mensagem])

    return {
        "json": str(caminho_json),
        "horarios_csv": str(caminho_horarios_csv),
        "mensagens_csv": str(caminho_mensagens_csv),
    }
