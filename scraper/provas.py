"""Coleta de provas/avaliacoes no portal."""

from __future__ import annotations

from selenium.webdriver.common.by import By


def coletar_provas(driver) -> list[dict[str, str]]:
    """Coleta provas com estrategia generica e resiliente."""
    provas: list[dict[str, str]] = []

    # Seletores genericos de apoio; podem ser ajustados ao portal real.
    seletores_linhas = [
        "tr[data-tipo='prova']",
        "tr.linha-prova",
        "div.prova-item",
        "li.prova-item",
    ]

    for seletor in seletores_linhas:
        linhas = driver.find_elements(By.CSS_SELECTOR, seletor)
        for linha in linhas:
            texto = (linha.text or "").strip()
            if not texto:
                continue

            provas.append(
                {
                    "disciplina": "",
                    "data": "",
                    "descricao": texto,
                }
            )

        if provas:
            break

    return provas
