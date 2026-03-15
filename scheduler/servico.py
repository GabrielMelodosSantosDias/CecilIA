"""Servico de agendamento simples para execucoes recorrentes."""

from __future__ import annotations

import logging
import time
from datetime import datetime


def _parsear_horario(texto: str) -> tuple[int, int]:
    """Converte HH:MM em tupla (hora, minuto)."""
    partes = texto.split(":")
    if len(partes) != 2:
        raise ValueError(f"Horario invalido: {texto}")

    hora = int(partes[0])
    minuto = int(partes[1])

    if hora < 0 or hora > 23 or minuto < 0 or minuto > 59:
        raise ValueError(f"Horario fora do intervalo: {texto}")

    return hora, minuto


def executar_agendador(callback_execucao, horarios_agendados: list[str]) -> None:
    """Executa callback nos horarios especificados, diariamente."""
    if not horarios_agendados:
        raise ValueError("Nenhum horario configurado para o scheduler.")

    horarios = [_parsear_horario(item) for item in horarios_agendados]
    horarios = sorted(set(horarios))

    ultimo_dia_executado: dict[tuple[int, int], str] = {}

    logging.info("Scheduler ativo. Horarios configurados: %s", ", ".join(horarios_agendados))

    while True:
        agora = datetime.now()
        dia = agora.strftime("%Y-%m-%d")

        for horario in horarios:
            hora, minuto = horario

            passou_do_horario = (agora.hour, agora.minute) >= (hora, minuto)
            ja_rodou_hoje = ultimo_dia_executado.get(horario) == dia

            if passou_do_horario and not ja_rodou_hoje:
                logging.info("Disparando execucao agendada para %02d:%02d", hora, minuto)
                codigo = callback_execucao()
                logging.info("Execucao agendada finalizada com codigo %s", codigo)
                ultimo_dia_executado[horario] = dia

        time.sleep(20)
