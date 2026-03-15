"""Rotina de login no portal academico."""

from __future__ import annotations

from pathlib import Path

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import PORTAL_PASSWORD, PORTAL_URL, PORTAL_USER, TIMEOUT


def _primeiro_utilizavel(elementos: list[WebElement]) -> WebElement | None:
    for elemento in elementos:
        if not elemento.is_enabled():
            continue
        rect = elemento.rect or {}
        if rect.get("width", 0) > 0 and rect.get("height", 0) > 0:
            return elemento

    for elemento in elementos:
        if elemento.is_enabled():
            return elemento

    return None


def _url_login() -> str:
    base = PORTAL_URL.strip()
    if "/login/" in base:
        return base
    if "#/" in base:
        base = base.split("#/", 1)[0]
    if not base.endswith("/"):
        base += "/"
    return base + "login/"


def _formulario_pronto(driver) -> bool:
    return bool(
        driver.execute_script(
            """
            const u = document.querySelector('#User');
            const p = document.querySelector('#Pass');
            const s = document.querySelector('input[type="submit"]');
            if (!u || !p || !s) return false;
            const ru = u.getBoundingClientRect();
            const rp = p.getBoundingClientRect();
            const rs = s.getBoundingClientRect();
            const resolvido = !String(s.value || '').includes('{{');
            return ru.width > 0 && ru.height > 0
                && rp.width > 0 && rp.height > 0
                && rs.width > 0 && rs.height > 0
                && !s.disabled
                && resolvido;
            """
        )
    )


def _aguardar_formulario(driver) -> None:
    espera = WebDriverWait(driver, TIMEOUT)
    espera.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    espera.until(lambda d: _formulario_pronto(d))


def _buscar_campos_login(driver) -> tuple[WebElement, WebElement, WebElement]:
    candidatos_usuario = ["#User", "input[name='User']", "#User2", "input[name='usuario']"]
    candidatos_senha = ["#Pass", "input[name='Pass']", "#Pass2", "input[name='senha']"]
    candidatos_botao = [
        "input[type='submit'][value='Acessar']",
        "input[type='submit']",
        "button[type='submit']",
    ]

    campo_usuario = None
    for seletor in candidatos_usuario:
        campo_usuario = _primeiro_utilizavel(driver.find_elements(By.CSS_SELECTOR, seletor))
        if campo_usuario:
            break

    campo_senha = None
    for seletor in candidatos_senha:
        campo_senha = _primeiro_utilizavel(driver.find_elements(By.CSS_SELECTOR, seletor))
        if campo_senha:
            break

    botao_entrar = None
    for seletor in candidatos_botao:
        botao_entrar = _primeiro_utilizavel(driver.find_elements(By.CSS_SELECTOR, seletor))
        if botao_entrar:
            break

    if not campo_usuario or not campo_senha or not botao_entrar:
        raise TimeoutException("Campos de login utilizaveis nao encontrados")

    return campo_usuario, campo_senha, botao_entrar


def _preencher_campo_js(driver, campo: WebElement, valor: str) -> None:
    driver.execute_script(
        "arguments[0].focus();"
        "arguments[0].value = arguments[1];"
        "arguments[0].dispatchEvent(new Event('input', { bubbles: true }));"
        "arguments[0].dispatchEvent(new Event('change', { bubbles: true }));"
        "arguments[0].dispatchEvent(new Event('blur', { bubbles: true }));",
        campo,
        valor,
    )


def _salvar_debug_login(driver, sufixo: str) -> None:
    pasta = Path("debug")
    pasta.mkdir(exist_ok=True)
    driver.save_screenshot(str(pasta / f"login_{sufixo}.png"))
    (pasta / f"login_{sufixo}.html").write_text(driver.page_source, encoding="utf-8")


def _portal_pos_login_pronto(driver) -> bool:
    """Confirma se a home autenticada do portal terminou de carregar."""
    url = (driver.current_url or "").lower()
    if "/login/" in url:
        return False

    try:
        texto = (driver.find_element(By.TAG_NAME, "body").text or "").strip()
    except Exception:
        return False

    if len(texto) < 500:
        return False

    if (
        len(driver.find_elements(By.CSS_SELECTOR, "li.menu-item, li[ng-click*='openMenuClick']"))
        > 0
    ):
        return True

    return "ra:" in texto.lower() or "alterar curso" in texto.lower()


def _abrir_login_com_retry(driver) -> None:
    """Tenta abrir e estabilizar o formulario de login em ate 3 tentativas."""
    ultimo_erro = None
    for tentativa in range(1, 4):
        try:
            try:
                driver.get(_url_login())
            except TimeoutException:
                pass

            _aguardar_formulario(driver)
            return
        except TimeoutException as erro:
            ultimo_erro = erro
            _salvar_debug_login(driver, f"tentativa_{tentativa}")
            try:
                driver.refresh()
            except Exception:
                pass

    raise TimeoutException("Formulario de login nao estabilizou") from ultimo_erro


def fazer_login(driver) -> None:
    try:
        _abrir_login_com_retry(driver)
        campo_usuario, campo_senha, botao_entrar = _buscar_campos_login(driver)
    except TimeoutException as erro:
        _salvar_debug_login(driver, "timeout")
        total_inputs = len(driver.find_elements(By.CSS_SELECTOR, "input"))
        raise RuntimeError(
            "Nao foi possivel localizar campos de login utilizaveis. "
            f"URL atual: {driver.current_url} | inputs encontrados: {total_inputs}. "
            "Arquivos salvos em debug/login_timeout.*"
        ) from erro

    _preencher_campo_js(driver, campo_usuario, PORTAL_USER)
    _preencher_campo_js(driver, campo_senha, PORTAL_PASSWORD)
    driver.execute_script("arguments[0].click();", botao_entrar)

    try:
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: "/login/" not in (d.current_url or "").lower()
        )
        WebDriverWait(driver, max(TIMEOUT, 120)).until(lambda d: _portal_pos_login_pronto(d))
    except TimeoutException as erro:
        _salvar_debug_login(driver, "apos_submit")
        raise RuntimeError(
            "Login enviado, mas portal nao carregou a home autenticada corretamente. "
            "Verifique credenciais ou bloqueio adicional. Arquivos: debug/login_apos_submit.*"
        ) from erro

    print("Login realizado com sucesso.")
