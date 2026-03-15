"""Configuracao e criacao do driver Selenium."""

import logging
import os

from selenium import webdriver
from selenium.common.exceptions import SessionNotCreatedException, WebDriverException
from selenium.webdriver.chrome.options import Options

from config import (
    CHROME_FALLBACK_USER_DATA_DIR,
    CHROME_PROFILE,
    CHROME_USER_DATA_DIR,
    HEADLESS,
    TIMEOUT,
)


def criar_driver() -> webdriver.Chrome:
    """Cria e retorna uma instancia do Chrome com opcoes padrao do projeto."""

    def montar_opcoes(caminho_perfil: str = "", nome_perfil: str = "") -> Options:
        opcoes = Options()

        if HEADLESS:
            opcoes.add_argument("--headless=new")

        opcoes.add_argument("--start-maximized")
        opcoes.add_argument("--window-size=1920,1080")
        opcoes.add_argument("--disable-gpu")
        opcoes.add_argument("--disable-blink-features=AutomationControlled")
        opcoes.add_argument("--no-sandbox")
        opcoes.add_argument("--disable-dev-shm-usage")

        if caminho_perfil:
            opcoes.add_argument(f"--user-data-dir={caminho_perfil}")
        if nome_perfil:
            opcoes.add_argument(f"--profile-directory={nome_perfil}")

        opcoes.page_load_strategy = "eager"
        return opcoes

    caminho_principal = CHROME_USER_DATA_DIR
    nome_principal = CHROME_PROFILE
    usa_perfil_principal = bool(caminho_principal or nome_principal)

    if usa_perfil_principal:
        try:
            opcoes_principal = montar_opcoes(caminho_principal, nome_principal)
            driver = webdriver.Chrome(options=opcoes_principal)
            driver.set_page_load_timeout(TIMEOUT)
            return driver
        except (SessionNotCreatedException, WebDriverException) as erro:
            logging.warning(
                "Falha ao iniciar Chrome com perfil compartilhado. "
                "Tentando perfil dedicado da CecilIA. Erro: %s",
                erro,
            )

    # Perfil dedicado para manter sessao (inclusive WhatsApp Web) sem conflitar
    # com o Chrome principal aberto pelo usuario.
    caminho_fallback = CHROME_FALLBACK_USER_DATA_DIR or ".chrome-cecilia-profile"
    if not os.path.isabs(caminho_fallback):
        caminho_fallback = os.path.abspath(caminho_fallback)
    os.makedirs(caminho_fallback, exist_ok=True)

    try:
        logging.info("Iniciando Chrome com perfil dedicado em: %s", caminho_fallback)
        opcoes_dedicado = montar_opcoes(caminho_perfil=caminho_fallback)
        driver = webdriver.Chrome(options=opcoes_dedicado)
    except (SessionNotCreatedException, WebDriverException) as erro:
        logging.warning(
            "Falha ao iniciar com perfil dedicado. "
            "Tentando iniciar sem perfil persistente. Erro: %s",
            erro,
        )
        opcoes_sem_perfil = montar_opcoes()
        driver = webdriver.Chrome(options=opcoes_sem_perfil)

    driver.set_page_load_timeout(TIMEOUT)
    return driver
