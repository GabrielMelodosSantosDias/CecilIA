"""Integracao WhatsApp Web via Selenium."""

from __future__ import annotations

import time
from urllib.parse import quote

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait

SELETORES_CHAT_PRONTO = [
    "#pane-side",
    "div[data-testid='chat-list']",
    "div[aria-label='Lista de conversas']",
]

SELETORES_CAIXA_MENSAGEM = [
    "footer div[contenteditable='true'][data-tab]",
    "div[aria-label='Digite uma mensagem'][contenteditable='true']",
    "div[title='Digite uma mensagem'][contenteditable='true']",
]

SELETORES_BOTAO_ENVIAR = [
    "span[data-icon='send']",
    "button[aria-label='Enviar']",
    "button[data-testid='compose-btn-send']",
]

SELETORES_QR = [
    "canvas[aria-label*='QR']",
    "canvas[aria-label*='code']",
    "div[data-ref] canvas",
]


def _normalizar_numero(numero: str) -> str:
    """Mantem apenas digitos no numero do WhatsApp."""
    return "".join(ch for ch in numero if ch.isdigit())


def _buscar_primeiro_visivel(driver: WebDriver, seletores: list[str]):
    """Retorna o primeiro elemento visivel encontrado nos seletores."""
    for seletor in seletores:
        elementos = driver.find_elements(By.CSS_SELECTOR, seletor)
        for elemento in elementos:
            try:
                if elemento.is_displayed():
                    return elemento
            except StaleElementReferenceException:
                continue
    return None


def _whatsapp_web_pronto(driver: WebDriver, timeout: int) -> bool:
    """Aguarda interface pronta, permitindo login por QR no primeiro uso."""
    inicio = time.time()
    while time.time() - inicio < timeout:
        if _buscar_primeiro_visivel(driver, SELETORES_CHAT_PRONTO):
            return True

        # Se o QR estiver visivel, continuamos aguardando para permitir o scan.
        if _buscar_primeiro_visivel(driver, SELETORES_QR):
            time.sleep(1)
            continue

        # Enquanto a pagina carrega sem elementos definitivos.
        time.sleep(0.5)

    return False


def _montar_url_envio(url_base: str, numero: str, mensagem: str) -> str:
    """Monta URL de envio direto para conversa no WhatsApp Web."""
    base = url_base.rstrip("/")
    return f"{base}/send?phone={numero}&text={quote(mensagem)}"


def enviar_mensagens_whatsapp_web(
    driver: WebDriver,
    mensagens: list[str],
    destinatario: str,
    limite: int = 10,
    url_base: str = "https://web.whatsapp.com",
    timeout_login: int = 180,
) -> dict[str, object]:
    """Envia mensagens via WhatsApp Web usando sessao persistente do navegador."""
    numero = _normalizar_numero(destinatario)
    enviadas = 0
    falhas = 0
    erros: list[str] = []
    mensagens_enviadas: list[str] = []

    driver.get(url_base)

    if not _whatsapp_web_pronto(driver, timeout=timeout_login):
        return {
            "enviadas": 0,
            "falhas": min(len(mensagens), limite),
            "erros": [
                "WhatsApp Web nao autenticado no perfil atual. "
                "Escaneie o QR nesse navegador e rode novamente."
            ],
            "mensagens_enviadas": [],
        }

    for mensagem in mensagens[:limite]:
        try:
            driver.get(_montar_url_envio(url_base, numero, mensagem))

            caixa = WebDriverWait(driver, 45).until(
                lambda d: _buscar_primeiro_visivel(d, SELETORES_CAIXA_MENSAGEM)
            )

            botao_enviar = _buscar_primeiro_visivel(driver, SELETORES_BOTAO_ENVIAR)
            if botao_enviar:
                driver.execute_script("arguments[0].click();", botao_enviar)
            else:
                caixa.send_keys(Keys.ENTER)

            time.sleep(1.2)
            enviadas += 1
            mensagens_enviadas.append(mensagem)

        except Exception as erro:  # noqa: BLE001
            falhas += 1
            erros.append(str(erro))

    return {
        "enviadas": enviadas,
        "falhas": falhas,
        "erros": erros,
        "mensagens_enviadas": mensagens_enviadas,
    }
