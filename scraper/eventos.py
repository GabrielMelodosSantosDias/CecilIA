"""Rotinas de navegacao e coleta de eventos academicos."""

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import TIMEOUT


def _texto_primeiro(item: WebElement, seletor: str) -> str:
    """Retorna o texto do primeiro elemento encontrado para um seletor."""
    elementos = item.find_elements(By.CSS_SELECTOR, seletor)
    if not elementos:
        return ""
    return elementos[0].text.strip()


def _coletar_avisos_portal(driver) -> list[dict[str, str]]:
    """Coleta avisos do portal (estrutura observada no HTML enviado)."""
    avisos = driver.find_elements(
        By.CSS_SELECTOR,
        "div[ng-repeat*='controller.Avisos'], div[id^='CodAviso-']",
    )

    eventos: list[dict[str, str]] = []

    for aviso in avisos:
        titulo = _texto_primeiro(aviso, "h1, h2, h3, h4, h5, strong")

        # Mantemos o formato padrao exigido nesta etapa.
        eventos.append(
            {
                "disciplina": "Avisos gerais",
                "titulo": titulo or "Aviso sem titulo",
                "data": "",
            }
        )

    return eventos


def abrir_area_eventos(driver) -> None:
    """Tenta abrir a area de agenda/calendario/eventos do portal."""
    espera = WebDriverWait(driver, TIMEOUT)

    # Se os avisos ja estiverem visiveis na tela inicial, seguimos sem clique.
    avisos_visiveis = driver.find_elements(By.CSS_SELECTOR, "div[id^='CodAviso-']")
    if avisos_visiveis:
        return

    # IMPORTANTE: os caminhos abaixo sao exemplos e devem ser ajustados.
    candidatos = [
        (
            By.XPATH,
            "//a[contains(., 'Agenda') or contains(., 'Calendário') or contains(., 'Atividades') or contains(., 'Avaliações')]",
        ),
        (
            By.XPATH,
            "//button[contains(., 'Agenda') or contains(., 'Calendário') or contains(., 'Atividades') or contains(., 'Avaliações')]",
        ),
        (
            By.CSS_SELECTOR,
            "a[href*='agenda'], a[href*='calendario'], a[href*='atividade'], a[href*='avaliacao']",
        ),
    ]

    ultimo_erro = None
    for seletor in candidatos:
        try:
            elemento = espera.until(EC.element_to_be_clickable(seletor))
            elemento.click()
            espera.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            return
        except TimeoutException as erro:
            ultimo_erro = erro

    raise RuntimeError(
        "Nao foi possivel abrir a area de eventos. "
        "Ajuste os seletores em scraper/eventos.py para o portal real."
    ) from ultimo_erro


def coletar_eventos(driver) -> list[dict[str, str]]:
    """Coleta eventos academicos e retorna uma lista de dicionarios."""
    espera = WebDriverWait(driver, TIMEOUT)
    espera.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    # 1) Estrutura real observada: avisos do portal.
    eventos_avisos = _coletar_avisos_portal(driver)
    if eventos_avisos:
        return eventos_avisos

    # 2) Fallback generico para outras telas de agenda/eventos.
    itens_evento = driver.find_elements(
        By.CSS_SELECTOR,
        ".evento, .card-evento, .item-evento, tr.evento, tr[data-evento]",
    )

    eventos_coletados: list[dict[str, str]] = []

    for item in itens_evento:
        disciplina = _texto_primeiro(item, ".disciplina, [data-campo='disciplina'], .materia")
        titulo = _texto_primeiro(item, ".titulo, .nome, [data-campo='titulo']")
        data = _texto_primeiro(item, ".data, time, [data-campo='data']")

        # Fallback simples para tabelas com colunas fixas.
        if not titulo:
            colunas = item.find_elements(By.CSS_SELECTOR, "td")
            if len(colunas) >= 3:
                disciplina = disciplina or colunas[0].text.strip()
                titulo = titulo or colunas[1].text.strip()
                data = data or colunas[2].text.strip()

        if not any([disciplina, titulo, data]):
            continue

        eventos_coletados.append(
            {
                "disciplina": disciplina,
                "titulo": titulo,
                "data": data,
            }
        )

    return eventos_coletados
