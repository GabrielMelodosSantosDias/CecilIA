"""Rotinas de identificacao e troca de curso no portal."""

from __future__ import annotations

import re
import time
import unicodedata

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement


SELETORES_BOTAO_CURSO = [
    "li.menu-item[title*='ALTERAR CURSO']",
    "li.menu-item[title*='Alterar Curso']",
    "span[title*='ALTERAR CURSO']",
    "span[title*='Alterar Curso']",
    "[ng-click*='alterarCurso']",
    "[ng-click*='AlterarCurso']",
]

SELETORES_OPCOES_CURSO = [
    "li[ng-repeat*='curso']",
    "li[ng-repeat*='Curso']",
    "a[ng-click*='alterarCurso']",
    "a[ng-click*='AlterarCurso']",
    ".dropdown-menu li",
    ".k-list .k-item",
    "li[role='option']",
]

PALAVRAS_INVALIDAS = {
    "alterar curso",
    "menu",
    "inicio",
    "sair",
    "home",
}


def _normalizar_texto(texto: str) -> str:
    texto_nfkd = unicodedata.normalize("NFKD", texto or "")
    sem_acento = "".join(ch for ch in texto_nfkd if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", sem_acento).strip().lower()


def _texto_limpo(elemento: WebElement) -> str:
    return re.sub(r"\s+", " ", (elemento.text or "")).strip()


def _primeiro_visivel(driver: WebDriver, seletores: list[str]) -> WebElement | None:
    for seletor in seletores:
        for elemento in driver.find_elements(By.CSS_SELECTOR, seletor):
            try:
                if elemento.is_displayed() and elemento.is_enabled():
                    return elemento
            except Exception:  # noqa: BLE001
                continue
    return None


def _abrir_seletor_curso(driver: WebDriver) -> bool:
    botao = _primeiro_visivel(driver, SELETORES_BOTAO_CURSO)
    if not botao:
        return False

    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", botao)
        driver.execute_script("arguments[0].click();", botao)
        time.sleep(0.6)
        return True
    except Exception:  # noqa: BLE001
        return False


def _parece_nome_curso(texto: str) -> bool:
    if not texto or len(texto) < 4:
        return False
    if len(texto) > 140:
        return False

    normalizado = _normalizar_texto(texto)
    if normalizado in PALAVRAS_INVALIDAS:
        return False
    if normalizado.startswith("alterar curso"):
        return False
    return any(ch.isalpha() for ch in texto)


def listar_cursos_disponiveis(driver: WebDriver, timeout_segundos: int = 10) -> list[str]:
    """Lista cursos visiveis no seletor de alteracao de curso."""
    if not _abrir_seletor_curso(driver):
        return []

    encontrados: list[str] = []
    vistos: set[str] = set()
    inicio = time.time()

    while time.time() - inicio <= timeout_segundos:
        achou_novos = False
        for seletor in SELETORES_OPCOES_CURSO:
            for elemento in driver.find_elements(By.CSS_SELECTOR, seletor):
                texto = _texto_limpo(elemento)
                if not _parece_nome_curso(texto):
                    continue

                chave = _normalizar_texto(texto)
                if chave in vistos:
                    continue

                vistos.add(chave)
                encontrados.append(texto)
                achou_novos = True

        if achou_novos:
            break
        time.sleep(0.4)

    return encontrados


def selecionar_curso(driver: WebDriver, curso: str) -> bool:
    """Tenta trocar para o curso informado pelo nome exibido."""
    alvo = _normalizar_texto(curso)
    if not alvo:
        return False

    if not _abrir_seletor_curso(driver):
        return False

    for seletor in SELETORES_OPCOES_CURSO:
        candidatos = driver.find_elements(By.CSS_SELECTOR, seletor)

        # Primeiro tenta match exato; depois contem.
        for estrategia in ("exato", "contido"):
            for elemento in candidatos:
                try:
                    if not elemento.is_displayed() or not elemento.is_enabled():
                        continue
                    texto = _texto_limpo(elemento)
                    if not _parece_nome_curso(texto):
                        continue

                    texto_norm = _normalizar_texto(texto)
                    bate = texto_norm == alvo if estrategia == "exato" else alvo in texto_norm
                    if not bate:
                        continue

                    driver.execute_script(
                        "arguments[0].scrollIntoView({block: 'center'});", elemento
                    )
                    driver.execute_script("arguments[0].click();", elemento)
                    time.sleep(1.6)
                    return True
                except Exception:  # noqa: BLE001
                    continue

    return False


def filtrar_cursos_alvo(cursos_disponiveis: list[str], cursos_alvo: list[str]) -> list[str]:
    """Filtra cursos disponiveis de acordo com a configuracao."""
    alvo_limpo = [item.strip() for item in cursos_alvo if item and item.strip()]
    if not cursos_disponiveis:
        return []
    if not alvo_limpo or "*" in alvo_limpo:
        return cursos_disponiveis

    alvo_norm = [_normalizar_texto(item) for item in alvo_limpo]
    selecionados: list[str] = []

    for curso in cursos_disponiveis:
        curso_norm = _normalizar_texto(curso)
        if any(item in curso_norm for item in alvo_norm):
            selecionados.append(curso)

    return selecionados
