"""Scheduler de tarefas recorrentes da CecilIA."""

from __future__ import annotations

import logging
import time
from datetime import datetime


def _parsear_horario(horario: str) -> tuple[int, int]:
    """Converte HH:MM para tupla de inteiros."""
    partes = (horario or "").split(":")
    if len(partes) != 2:
        raise ValueError(f"Horario invalido: {horario}")

    hora = int(partes[0])
    minuto = int(partes[1])

    if not (0 <= hora <= 23 and 0 <= minuto <= 59):
        raise ValueError(f"Horario fora do intervalo: {horario}")

    return hora, minuto


def executar_tarefas_agendadas(callback, horarios_agendados: list[str]) -> None:
    """Executa callback diariamente nos horarios definidos."""
    if not horarios_agendados:
        raise ValueError("Nenhum horario configurado no scheduler.")

    horarios = sorted({_parsear_horario(item) for item in horarios_agendados})
    ultimo_dia_executado: dict[tuple[int, int], str] = {}

    logging.info("Scheduler ativo. Horarios: %s", ", ".join(horarios_agendados))

    while True:
        agora = datetime.now()
        dia = agora.strftime("%Y-%m-%d")

        for horario in horarios:
            hora, minuto = horario
            passou = (agora.hour, agora.minute) >= (hora, minuto)
            ja_rodou = ultimo_dia_executado.get(horario) == dia

            if passou and not ja_rodou:
                logging.info("Disparando tarefa agendada: %02d:%02d", hora, minuto)
                codigo = callback()
                logging.info("Tarefa finalizada com codigo %s", codigo)
                ultimo_dia_executado[horario] = dia

        time.sleep(20)
