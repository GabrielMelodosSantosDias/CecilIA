"""Integracao WhatsApp Web via Selenium (numero e grupos por nome)."""

from __future__ import annotations

import time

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
    "footer div[contenteditable='true']",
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

SELETORES_CAIXA_BUSCA = [
    "div[role='textbox'][aria-label*='Pesquisar']",
    "div[role='textbox'][title*='Pesquisar']",
    "div[contenteditable='true'][data-tab='3']",
]


def _sanitizar_para_chromedriver(texto: str) -> str:
    """Remove/substitui caracteres fora do BMP para evitar falha no send_keys."""
    texto_limpo = texto or ""
    substituicoes = {
        "👨‍🏫": "Docente",
        "👩‍🏫": "Docente",
        "🧑‍🏫": "Docente",
        "📚": "Aula",
        "📅": "Data",
        "📍": "Sala",
        "⏰": "Horario",
        "✅": "OK",
        "⚠️": "Alerta",
        "✨": "",
        "🔵": "",
        "🩵": "",
    }

    for origem, destino in substituicoes.items():
        texto_limpo = texto_limpo.replace(origem, destino)

    return "".join(ch for ch in texto_limpo if ord(ch) <= 0xFFFF)


def _normalizar_numero(numero: str) -> str:
    return "".join(ch for ch in numero if ch.isdigit())


def _eh_numero_whatsapp(destinatario: str) -> bool:
    numero = _normalizar_numero(destinatario)
    texto = (destinatario or "").strip()
    return len(numero) >= 10 and all(ch.isdigit() or ch in "+-() " for ch in texto)


def _buscar_primeiro_visivel(driver: WebDriver, seletores: list[str]):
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
    inicio = time.time()
    while time.time() - inicio < timeout:
        if _buscar_primeiro_visivel(driver, SELETORES_CHAT_PRONTO):
            return True
        if _buscar_primeiro_visivel(driver, SELETORES_QR):
            time.sleep(1)
            continue
        time.sleep(0.5)
    return False


def _montar_url_chat_por_numero(url_base: str, numero: str) -> str:
    base = url_base.rstrip("/")
    return f"{base}/send?phone={numero}"


def _abrir_conversa_por_nome(driver: WebDriver, url_base: str, nome_chat: str) -> bool:
    driver.get(url_base.rstrip("/"))
    if not _whatsapp_web_pronto(driver, timeout=90):
        return False

    caixa_busca = WebDriverWait(driver, 30).until(
        lambda d: _buscar_primeiro_visivel(d, SELETORES_CAIXA_BUSCA)
    )
    caixa_busca.click()
    caixa_busca.send_keys(Keys.CONTROL, "a")
    caixa_busca.send_keys(Keys.BACKSPACE)
    caixa_busca.send_keys(nome_chat)
    time.sleep(1.3)

    candidatos = driver.find_elements(By.CSS_SELECTOR, "span[title]")
    nome_normalizado = (nome_chat or "").strip().lower()

    selecionado = None
    for candidato in candidatos:
        titulo = (candidato.get_attribute("title") or "").strip()
        if titulo.lower() == nome_normalizado:
            selecionado = candidato
            break

    if not selecionado:
        for candidato in candidatos:
            titulo = (candidato.get_attribute("title") or "").strip().lower()
            if nome_normalizado and nome_normalizado in titulo:
                selecionado = candidato
                break

    if not selecionado:
        return False

    driver.execute_script("arguments[0].click();", selecionado)
    time.sleep(0.8)
    return True


def _enviar_texto_no_chat(driver: WebDriver, mensagem: str) -> None:
    caixa = WebDriverWait(driver, 45).until(
        lambda d: _buscar_primeiro_visivel(d, SELETORES_CAIXA_MENSAGEM)
    )
    caixa.click()
    caixa.send_keys(Keys.CONTROL, "a")
    caixa.send_keys(Keys.BACKSPACE)

    linhas = _sanitizar_para_chromedriver(mensagem).splitlines()
    if not linhas:
        linhas = [""]

    # Usa Shift+Enter para quebrar linha sem enviar a mensagem no meio.
    for indice, linha in enumerate(linhas):
        if linha:
            caixa.send_keys(linha)
        if indice < len(linhas) - 1:
            caixa.send_keys(Keys.SHIFT, Keys.ENTER)

    botao_enviar = _buscar_primeiro_visivel(driver, SELETORES_BOTAO_ENVIAR)
    if botao_enviar:
        driver.execute_script("arguments[0].click();", botao_enviar)
    else:
        caixa.send_keys(Keys.ENTER)


def _abrir_conversa_por_numero(driver: WebDriver, url_base: str, numero: str) -> bool:
    driver.get(_montar_url_chat_por_numero(url_base, numero))
    try:
        WebDriverWait(driver, 45).until(
            lambda d: _buscar_primeiro_visivel(d, SELETORES_CAIXA_MENSAGEM)
        )
        return True
    except Exception:  # noqa: BLE001
        return False


def enviar_mensagens_whatsapp_web(
    driver: WebDriver,
    mensagens: list[str],
    destinatario: str,
    limite: int = 10,
    url_base: str = "https://web.whatsapp.com",
    timeout_login: int = 180,
) -> dict[str, object]:
    """Envia mensagens via WhatsApp Web para numero ou grupo (nome do chat)."""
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

    destino_numero = _eh_numero_whatsapp(destinatario)
    numero = _normalizar_numero(destinatario)
    nome_chat = (destinatario or "").strip()

    for mensagem in mensagens[:limite]:
        try:
            if destino_numero:
                if not _abrir_conversa_por_numero(driver, url_base, numero):
                    raise RuntimeError(f"Conversa por numero nao disponivel: {numero}")
            else:
                if not _abrir_conversa_por_nome(driver, url_base, nome_chat):
                    raise RuntimeError(f"Chat de grupo/contato nao encontrado: {nome_chat}")

            _enviar_texto_no_chat(driver, mensagem)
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
