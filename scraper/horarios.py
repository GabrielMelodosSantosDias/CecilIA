"""Coleta automatica do quadro de horarios e formatacao da agenda da CecilIA."""

from __future__ import annotations

import re
import time
import unicodedata
from datetime import date, datetime
from pathlib import Path

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import TIMEOUT

MAPA_DIA_SEMANA = {
    0: "segunda",
    1: "terca",
    2: "quarta",
    3: "quinta",
    4: "sexta",
    5: "sabado",
    6: "domingo",
}

PALAVRAS_MINUSCULAS = {
    "a",
    "as",
    "ao",
    "aos",
    "com",
    "da",
    "das",
    "de",
    "del",
    "della",
    "do",
    "dos",
    "e",
    "em",
    "na",
    "nas",
    "no",
    "nos",
    "para",
    "por",
}

SIGLAS_FIXAS = {
    "CAD",
    "EAD",
    "MEC",
    "PC",
    "TI",
    "UNIV",
    "AVA",
    "EPSON",
    "LAB",
}

NOMES_FEMININOS_COMUNS = {
    "ana",
    "beatriz",
    "bruna",
    "camila",
    "clarissa",
    "fernanda",
    "gabriela",
    "jessica",
    "juliana",
    "karina",
    "kelly",
    "larissa",
    "leticia",
    "luciana",
    "maria",
    "patricia",
    "renata",
}

NOMES_MASCULINOS_COMUNS = {
    "andre",
    "bruno",
    "carlos",
    "daniel",
    "eduardo",
    "fabio",
    "fernando",
    "gabriel",
    "joao",
    "jose",
    "leonardo",
    "luis",
    "mario",
    "marcos",
    "paulo",
    "rafael",
    "ricardo",
    "yuri",
}


def _normalizar_texto_base(texto: str) -> str:
    """Normaliza texto para comparacoes internas."""
    texto_nfkd = unicodedata.normalize("NFKD", texto or "")
    sem_acento = "".join(ch for ch in texto_nfkd if not unicodedata.combining(ch))
    return sem_acento.lower().strip()


def _normalizar_espacos(texto: str) -> str:
    """Remove repeticoes de espaco."""
    return re.sub(r"\s+", " ", texto or "").strip()


def _quadro_ja_visivel(driver: WebDriver) -> bool:
    """Indica se a grade de horarios ja esta carregada."""
    return len(driver.find_elements(By.CSS_SELECTOR, "td.quadro-horario-celula")) > 0


def _portal_pronto(driver: WebDriver) -> bool:
    """Indica se a tela principal do portal ja foi renderizada."""
    try:
        texto = driver.find_element(By.TAG_NAME, "body").text or ""
    except Exception:
        return False

    return len(texto.strip()) >= 500


def _base_portal(driver: WebDriver) -> str:
    """Retorna URL base do portal sem fragmento."""
    atual = driver.current_url or ""
    if "#/" in atual:
        return atual.split("#/", 1)[0]
    return atual


def _ir_para_dashboard(driver: WebDriver) -> None:
    """Forca navegacao para dashboard principal do portal."""
    base = _base_portal(driver)
    if not base:
        return
    try:
        driver.get(f"{base}#/")
    except TimeoutException:
        pass


def _esperar_quadro(driver: WebDriver, tempo_maximo: int) -> bool:
    """Aguarda o carregamento da grade por um periodo."""
    try:
        WebDriverWait(driver, tempo_maximo).until(
            lambda drv: len(drv.find_elements(By.CSS_SELECTOR, "td.quadro-horario-celula")) > 0
        )
        return True
    except Exception:
        return False


def _tentar_rotas_diretas(driver: WebDriver) -> bool:
    """Tenta acessar o quadro por rotas conhecidas."""
    base = _base_portal(driver)
    if not base:
        return False

    rotas = [
        "#/quadro-horario",
        "#/quadro-horarios",
        "#/horario",
        "#/horarios",
    ]

    for rota in rotas:
        try:
            driver.get(f"{base}{rota}")
        except Exception:
            pass

        if _esperar_quadro(driver, min(TIMEOUT, 20)):
            return True

    return False


def _tentar_menu_lateral(driver: WebDriver) -> bool:
    """Tenta abrir o quadro clicando no menu lateral."""
    seletores = [
        "li.menu-item[title*='Quadro de Hor']",
        "span[title*='Quadro de Hor']",
        "li.menu-item[title*='Horario']",
        "li.menu-item[title*='Horário']",
        "span[title*='Horario']",
        "span[title*='Horário']",
    ]

    for seletor in seletores:
        elementos = driver.find_elements(By.CSS_SELECTOR, seletor)
        if not elementos:
            continue

        for elemento in elementos:
            try:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
                driver.execute_script("arguments[0].click();", elemento)
            except Exception:
                continue

            if _esperar_quadro(driver, min(TIMEOUT, 20)):
                return True

    return False


def abrir_quadro_horarios(driver: WebDriver) -> None:
    """Abre o quadro de horarios com estrategia automatica resiliente."""
    if _quadro_ja_visivel(driver):
        return

    ultimo_erro: Exception | None = None

    for _tentativa in range(3):
        try:
            # Em algumas sessoes o portal fica parado em #/main?key sem montar layout.
            if not _portal_pronto(driver):
                _ir_para_dashboard(driver)

            WebDriverWait(driver, min(TIMEOUT, 40)).until(lambda drv: _portal_pronto(drv))

            if _tentar_rotas_diretas(driver):
                return

            if _tentar_menu_lateral(driver):
                return

            # Ultimo fallback da tentativa: alterna menu e tenta novamente.
            botoes_menu = driver.find_elements(
                By.CSS_SELECTOR, "li.item-menu, span[title='Menu'], .ico-menu"
            )
            for botao in botoes_menu:
                try:
                    driver.execute_script("arguments[0].click();", botao)
                    time.sleep(0.5)
                    if _tentar_menu_lateral(driver):
                        return
                except Exception:
                    continue

        except Exception as erro:
            ultimo_erro = erro

        try:
            driver.refresh()
            time.sleep(1)
        except Exception:
            pass

    try:
        pasta = Path("debug")
        pasta.mkdir(exist_ok=True)
        driver.save_screenshot(str(pasta / "horarios_falha.png"))
        (pasta / "horarios_falha.html").write_text(driver.page_source, encoding="utf-8")
    except Exception:
        pass

    raise RuntimeError(
        "Nao foi possivel abrir o quadro de horarios automaticamente. "
        "Ajuste os seletores em scraper/horarios.py."
    ) from ultimo_erro


def _normalizar_rotulo_dia_semana(rotulo: str) -> str:
    """Converte texto de dia da semana para chave interna."""
    texto = _normalizar_texto_base(rotulo).replace("-feira", "")
    if "segunda" in texto:
        return "segunda"
    if "terca" in texto:
        return "terca"
    if "quarta" in texto:
        return "quarta"
    if "quinta" in texto:
        return "quinta"
    if "sexta" in texto:
        return "sexta"
    if "sabado" in texto:
        return "sabado"
    if "domingo" in texto:
        return "domingo"
    return ""


def _mapear_coluna_para_dia_semana(driver: WebDriver) -> dict[int, str]:
    """Mapeia o indice de coluna da grade para o dia da semana."""
    mapa: dict[int, str] = {}
    cabecalhos = driver.find_elements(By.CSS_SELECTOR, "thead.k-grid-header th[data-index]")

    for cabecalho in cabecalhos:
        indice = (cabecalho.get_attribute("data-index") or "").strip()
        if not indice.isdigit():
            continue

        indice_int = int(indice)
        if indice_int == 0:
            continue

        dia = _normalizar_rotulo_dia_semana(cabecalho.text or "")
        if dia:
            mapa[indice_int] = dia

    return mapa


def _selecionar_coluna_dia_atual(driver: WebDriver) -> bool:
    """Tenta selecionar a coluna correspondente ao dia atual."""
    dia_alvo = MAPA_DIA_SEMANA.get(datetime.now().weekday(), "")
    if not dia_alvo:
        return False

    cabecalhos = driver.find_elements(By.CSS_SELECTOR, "thead.k-grid-header th[data-index]")
    for cabecalho in cabecalhos:
        try:
            indice = int((cabecalho.get_attribute("data-index") or "0").strip())
        except ValueError:
            continue

        if indice == 0:
            continue

        dia = _normalizar_rotulo_dia_semana(cabecalho.text or "")
        if dia != dia_alvo:
            continue

        try:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", cabecalho)
            driver.execute_script("arguments[0].click();", cabecalho)
            time.sleep(0.4)
            return True
        except Exception:
            return False

    return False


def _extrair_disciplina_e_periodo(celula: WebElement) -> tuple[str, str]:
    """Extrai dados basicos da celula do quadro."""
    disciplina = ""
    periodo = ""

    nome_disciplina = celula.find_elements(By.CSS_SELECTOR, ".quadro-horario-disciplina")
    if nome_disciplina:
        disciplina = (nome_disciplina[0].text or "").strip()

    info_periodo = celula.find_elements(By.CSS_SELECTOR, ".quadro-horario-infoPredioSala")
    if info_periodo:
        periodo = (info_periodo[0].text or "").strip()

    return disciplina, periodo


def _parsear_detalhes_modal(texto_modal: str) -> dict[str, str]:
    """Converte texto do modal em campos estruturados."""
    dados = {
        "horario": "",
        "data_horario": "",
        "predio": "",
        "bloco": "",
        "sala": "",
        "professor": "",
    }

    linhas = [linha.strip() for linha in (texto_modal or "").splitlines() if linha.strip()]
    indice = 0
    while indice < len(linhas):
        linha = linhas[indice]
        linha_sem_asterisco = linha.replace("*", "").strip()
        if ":" not in linha_sem_asterisco:
            indice += 1
            continue

        chave, valor = linha_sem_asterisco.split(":", 1)
        chave_normalizada = _normalizar_texto_base(chave)
        valor_limpo = valor.strip()

        # Alguns campos aparecem em duas linhas: "Professor(es):" + proxima linha.
        if not valor_limpo and indice + 1 < len(linhas):
            proxima = linhas[indice + 1].strip()
            if ":" not in proxima:
                valor_limpo = proxima
                indice += 1

        if (
            "horario" in chave_normalizada
            and "data" not in chave_normalizada
            and "informa" not in chave_normalizada
        ):
            dados["horario"] = valor_limpo
        elif "data" in chave_normalizada:
            dados["data_horario"] = valor_limpo
        elif "predio" in chave_normalizada:
            dados["predio"] = valor_limpo
        elif "bloco" in chave_normalizada:
            dados["bloco"] = valor_limpo
        elif "sala" in chave_normalizada:
            dados["sala"] = valor_limpo
        elif "professor" in chave_normalizada:
            dados["professor"] = valor_limpo

        indice += 1

    return dados


def _coletar_detalhes_por_modal(driver: WebDriver, celula: WebElement) -> dict[str, str]:
    """Tenta abrir o modal de detalhes da aula e extrair informacoes."""
    espera = WebDriverWait(driver, TIMEOUT)

    dados_vazios = {
        "horario": "",
        "data_horario": "",
        "predio": "",
        "bloco": "",
        "sala": "",
        "professor": "",
    }

    alvos_click = celula.find_elements(
        By.CSS_SELECTOR, "span[ng-click], a[ng-click], .glyphicon-asterisk"
    )
    if not alvos_click:
        return dados_vazios

    # Alguns cards falham no primeiro clique; tentamos novamente.
    for indice_tentativa in range(3):
        alvo = alvos_click[min(indice_tentativa, len(alvos_click) - 1)]
        try:
            driver.execute_script("arguments[0].click();", alvo)
        except Exception:
            continue

        try:
            modal = espera.until(
                EC.visibility_of_element_located(
                    (
                        By.CSS_SELECTOR,
                        ".modal.show, .modal.in, .modal-dialog, .popover, .bootbox",
                    )
                )
            )
            texto_modal = (modal.text or "").strip()
            dados = _parsear_detalhes_modal(texto_modal)
        except TimeoutException:
            dados = dados_vazios
        finally:
            botoes_fechar = driver.find_elements(
                By.CSS_SELECTOR,
                ".modal.show button.close, .modal.in button.close, .bootbox .close, .modal button[data-dismiss='modal']",
            )
            if botoes_fechar:
                driver.execute_script("arguments[0].click();", botoes_fechar[0])

        if any(
            [dados["horario"], dados["sala"], dados["professor"], dados["bloco"], dados["predio"]]
        ):
            return dados

        time.sleep(0.3)

    return dados_vazios


def _extrair_horario_linha(celula: WebElement) -> str:
    """Extrai horario da linha da grade quando o modal nao preencher esse campo."""
    try:
        linha = celula.find_element(By.XPATH, "./ancestor::tr[1]")
        faixa = linha.find_element(By.CSS_SELECTOR, ".quadro-horario-faixahorario")
        partes = [parte.strip() for parte in (faixa.text or "").splitlines() if parte.strip()]
        if len(partes) >= 2:
            return f"{partes[0]} - {partes[1]}"
        if len(partes) == 1:
            return partes[0]
    except Exception:
        return ""

    return ""


def _extrair_inicio_fim_horario(horario: str) -> tuple[str, str]:
    """Extrai hora inicial e final a partir de um texto de horario."""
    texto = (horario or "").replace("às", "-").replace("as", "-")
    correspondencia = re.search(r"(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})", texto)
    if correspondencia:
        return correspondencia.group(1), correspondencia.group(2)

    unico = re.search(r"(\d{2}:\d{2})", texto)
    if unico:
        return unico.group(1), ""

    return "", ""


def _extrair_data_exata(texto: str) -> str:
    """Retorna data unica em dd/mm/aaaa quando existir no texto."""
    datas = re.findall(r"\b\d{2}/\d{2}/\d{4}\b", texto or "")
    if len(datas) == 1:
        return datas[0]
    return ""


def _possui_dados_academicos_minimos(
    disciplina: str,
    periodo: str,
    detalhes: dict[str, str],
) -> bool:
    """Evita registrar celulas vazias/placeholder como aula real."""
    disciplina_limpa = (disciplina or "").strip()
    periodo_limpo = (periodo or "").strip()
    professor = (detalhes.get("professor") or "").strip()
    sala = (detalhes.get("sala") or "").strip()
    data_horario = (detalhes.get("data_horario") or "").strip()

    if disciplina_limpa:
        return True

    # Sem disciplina, so aceitamos quando houver sinal academico forte.
    return bool(professor or sala or data_horario or periodo_limpo)


def coletar_horarios(driver: WebDriver) -> list[dict[str, str]]:
    """Coleta o quadro de horarios de forma automatica."""
    espera = WebDriverWait(driver, TIMEOUT)
    espera.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    _selecionar_coluna_dia_atual(driver)
    mapa_coluna_dia = _mapear_coluna_para_dia_semana(driver)
    celulas = driver.find_elements(By.CSS_SELECTOR, "td.quadro-horario-celula")

    horarios: list[dict[str, str]] = []
    for celula in celulas:
        disciplina, periodo = _extrair_disciplina_e_periodo(celula)
        detalhes = _coletar_detalhes_por_modal(driver, celula)

        horario = (detalhes.get("horario") or "").strip() or _extrair_horario_linha(celula)
        hora_inicio, hora_fim = _extrair_inicio_fim_horario(horario)
        data_exata = _extrair_data_exata((detalhes.get("data_horario") or "").strip())

        try:
            indice_coluna = int(
                driver.execute_script("return arguments[0].cellIndex;", celula) or 0
            )
        except Exception:
            indice_coluna = 0

        classe_celula = (celula.get_attribute("class") or "").strip()
        coluna_selecionada = "selectedCol" in classe_celula
        dia_semana = mapa_coluna_dia.get(indice_coluna, "")

        if not _possui_dados_academicos_minimos(disciplina, periodo, detalhes):
            continue

        horarios.append(
            {
                "data": data_exata,
                "hora_inicio": hora_inicio,
                "hora_fim": hora_fim,
                "disciplina": disciplina,
                "periodo": periodo,
                "horario": horario,
                "data_horario": (detalhes.get("data_horario") or "").strip() or periodo,
                "predio": (detalhes.get("predio") or "").strip(),
                "bloco": (detalhes.get("bloco") or "").strip(),
                "sala": (detalhes.get("sala") or "").strip(),
                "professor": (detalhes.get("professor") or "").strip(),
                "dia_semana": dia_semana,
                "coluna_selecionada": "true" if coluna_selecionada else "false",
            }
        )

    return horarios


def normalizar_horarios(horarios: list[dict[str, str]]) -> list[dict[str, str]]:
    """Preenche lacunas de campos estaticos usando referencia da mesma disciplina."""
    if not horarios:
        return []

    valores_por_disciplina: dict[str, dict[str, set[str]]] = {}
    for aula in horarios:
        disciplina = (aula.get("disciplina") or "").strip()
        if not disciplina:
            continue

        atual = valores_por_disciplina.setdefault(
            disciplina,
            {
                "predio": set(),
                "bloco": set(),
                "sala": set(),
                "professor": set(),
            },
        )
        for campo in ["predio", "bloco", "sala", "professor"]:
            valor = (aula.get(campo) or "").strip()
            if valor:
                atual[campo].add(valor)

    referencia_segura_por_disciplina: dict[str, dict[str, str]] = {}
    for disciplina, campos in valores_por_disciplina.items():
        referencia_segura_por_disciplina[disciplina] = {}
        for campo, valores in campos.items():
            # So propagamos quando ha consenso (um unico valor conhecido).
            if len(valores) == 1:
                referencia_segura_por_disciplina[disciplina][campo] = next(iter(valores))

    resultado: list[dict[str, str]] = []
    for aula in horarios:
        disciplina = (aula.get("disciplina") or "").strip()
        referencia = referencia_segura_por_disciplina.get(disciplina, {})

        aula_normalizada = dict(aula)
        for campo in ["predio", "bloco", "sala", "professor"]:
            if not (aula_normalizada.get(campo) or "").strip():
                aula_normalizada[campo] = referencia.get(campo, "")

        if not (aula_normalizada.get("horario") or "").strip():
            inicio = (aula_normalizada.get("hora_inicio") or "").strip()
            fim = (aula_normalizada.get("hora_fim") or "").strip()
            if inicio and fim:
                aula_normalizada["horario"] = f"{inicio} - {fim}"

        resultado.append(aula_normalizada)

    return resultado


def deduplicar_horarios(horarios: list[dict[str, str]]) -> list[dict[str, str]]:
    """Remove duplicatas exatas de horarios preservando ordem."""
    vistos: set[tuple[str, ...]] = set()
    unicos: list[dict[str, str]] = []

    for aula in horarios:
        chave = (
            (aula.get("data") or "").strip().lower(),
            (aula.get("dia_semana") or "").strip().lower(),
            (aula.get("disciplina") or "").strip().lower(),
            (aula.get("hora_inicio") or "").strip().lower(),
            (aula.get("hora_fim") or "").strip().lower(),
            (aula.get("horario") or "").strip().lower(),
            (aula.get("sala") or "").strip().lower(),
            (aula.get("professor") or "").strip().lower(),
        )

        if chave in vistos:
            continue

        vistos.add(chave)
        unicos.append(aula)

    return unicos


def _resolver_data_alvo(data_alvo: str | date | datetime | None) -> date:
    """Converte data alvo para objeto date."""
    if isinstance(data_alvo, datetime):
        return data_alvo.date()
    if isinstance(data_alvo, date):
        return data_alvo

    if isinstance(data_alvo, str) and data_alvo.strip():
        try:
            return datetime.strptime(data_alvo.strip(), "%d/%m/%Y").date()
        except ValueError:
            pass

    return datetime.now().date()


def _normalizar_estrutura_aula(aula: dict[str, str]) -> dict[str, str]:
    """Ajusta chaves para um formato unico de aula."""
    item = dict(aula)

    item["disciplina"] = (item.get("disciplina") or item.get("materia") or "").strip()
    item["sala"] = (item.get("sala") or "").strip()
    item["professor"] = (item.get("professor") or item.get("docente") or "").strip()

    data_aula = (item.get("data") or "").strip()
    if not data_aula:
        data_aula = _extrair_data_exata((item.get("data_horario") or "").strip())
    if not data_aula:
        data_aula = _extrair_data_exata((item.get("periodo") or "").strip())
    item["data"] = data_aula

    horario = (item.get("horario") or "").strip()
    hora_inicio = (item.get("hora_inicio") or "").strip()
    hora_fim = (item.get("hora_fim") or "").strip()

    if not hora_inicio or not hora_fim:
        inicio_extraido, fim_extraido = _extrair_inicio_fim_horario(horario)
        hora_inicio = hora_inicio or inicio_extraido
        hora_fim = hora_fim or fim_extraido

    item["hora_inicio"] = hora_inicio
    item["hora_fim"] = hora_fim

    if not horario and hora_inicio and hora_fim:
        horario = f"{hora_inicio} - {hora_fim}"
    item["horario"] = horario

    item["dia_semana"] = _normalizar_rotulo_dia_semana(item.get("dia_semana") or "")
    item["coluna_selecionada"] = (
        "true"
        if str(item.get("coluna_selecionada", "")).strip().lower()
        in {
            "1",
            "true",
            "sim",
            "yes",
        }
        else "false"
    )

    return item


def filtrar_aulas_do_dia(
    aulas: list[dict[str, str]], data_alvo: str | date | datetime | None
) -> list[dict[str, str]]:
    """Filtra apenas aulas da data desejada."""
    data_referencia = _resolver_data_alvo(data_alvo)
    data_referencia_str = data_referencia.strftime("%d/%m/%Y")
    dia_semana_referencia = MAPA_DIA_SEMANA[data_referencia.weekday()]

    aulas_normalizadas = [_normalizar_estrutura_aula(aula) for aula in aulas]

    aulas_data_exata = [
        aula for aula in aulas_normalizadas if (aula.get("data") or "") == data_referencia_str
    ]
    if aulas_data_exata:
        return aulas_data_exata

    aulas_coluna_selecionada = [
        aula for aula in aulas_normalizadas if aula.get("coluna_selecionada") == "true"
    ]
    if aulas_coluna_selecionada:
        for aula in aulas_coluna_selecionada:
            aula["data"] = data_referencia_str
        return aulas_coluna_selecionada

    aulas_por_dia_semana = [
        aula
        for aula in aulas_normalizadas
        if (aula.get("dia_semana") or "") == dia_semana_referencia
    ]
    for aula in aulas_por_dia_semana:
        aula["data"] = data_referencia_str

    return aulas_por_dia_semana


def _chave_ordenacao_horario(aula: dict[str, str]) -> tuple[int, int, str]:
    """Monta chave ordenavel por horario inicial."""
    hora_inicio = (aula.get("hora_inicio") or "").strip()
    if not hora_inicio:
        hora_inicio, _ = _extrair_inicio_fim_horario(aula.get("horario") or "")

    if re.fullmatch(r"\d{2}:\d{2}", hora_inicio):
        hora, minuto = hora_inicio.split(":", 1)
        return int(hora), int(minuto), (aula.get("disciplina") or "").strip().lower()

    return 99, 99, (aula.get("disciplina") or "").strip().lower()


def ordenar_aulas_por_horario(aulas: list[dict[str, str]]) -> list[dict[str, str]]:
    """Ordena aulas por horario inicial."""
    return sorted(aulas, key=_chave_ordenacao_horario)


def _formatar_titulo_texto(texto: str) -> str:
    """Converte caixa alta em texto mais agradavel para leitura."""
    texto_tratado = _normalizar_espacos((texto or "").replace("LAB.", "LAB. "))
    texto_tratado = texto_tratado.replace("/", " / ")
    texto_tratado = texto_tratado.replace("-", " - ")
    texto_tratado = _normalizar_espacos(texto_tratado)

    if not texto_tratado:
        return ""

    tokens = texto_tratado.split(" ")
    resultado: list[str] = []

    for indice, token in enumerate(tokens):
        if token in {"-", "/", "|"}:
            resultado.append(token)
            continue

        token_sem_ponto = token.replace(".", "")
        token_maiusculo = token_sem_ponto.upper()
        token_chave = _normalizar_texto_base(token_sem_ponto)

        if token_maiusculo in SIGLAS_FIXAS:
            novo = token_maiusculo
            if token.endswith("."):
                novo += "."
            resultado.append(novo)
            continue

        if token_chave in PALAVRAS_MINUSCULAS and indice > 0:
            resultado.append(token.lower())
            continue

        resultado.append(token[:1].upper() + token[1:].lower())

    texto_final = " ".join(resultado)
    texto_final = _normalizar_espacos(texto_final)
    return texto_final


def normalizar_sala(texto: str) -> str:
    """Melhora legibilidade da informacao de sala."""
    texto_sala = _formatar_titulo_texto(texto or "")
    if not texto_sala:
        return "Não informado"

    texto_sala = texto_sala.replace("Lab. De", "Lab. de")
    texto_sala = texto_sala.replace(" / ", " / ")
    return texto_sala


def _normalizar_nome_exibicao(texto: str) -> str:
    """Normaliza nome de disciplina/professor para exibir no WhatsApp."""
    nome = _formatar_titulo_texto(texto or "")
    if not nome:
        return "Não informado"
    return nome


def obter_titulo_docente(nome_disciplina_ou_professor: str) -> str:
    """Retorna titulo mais adequado para docente com heuristica simples."""
    nome = (nome_disciplina_ou_professor or "").strip()
    if not nome:
        return "Docente"

    primeiro_nome = _normalizar_texto_base(nome.split()[0])
    if primeiro_nome in NOMES_FEMININOS_COMUNS:
        return "Professora"
    if primeiro_nome in NOMES_MASCULINOS_COMUNS:
        return "Professor"
    return "Docente"


def _emoji_docente(titulo_docente: str) -> str:
    """Seleciona emoji de docente conforme titulo inferido."""
    if titulo_docente == "Professora":
        return "👩‍🏫"
    if titulo_docente == "Professor":
        return "👨‍🏫"
    return "🧑‍🏫"


def _marcador_aula(indice: int) -> str:
    """Retorna marcador visual para cada item da agenda."""
    marcadores = {
        1: "1️⃣",
        2: "2️⃣",
        3: "3️⃣",
        4: "4️⃣",
        5: "5️⃣",
        6: "6️⃣",
        7: "7️⃣",
        8: "8️⃣",
        9: "9️⃣",
    }
    return marcadores.get(indice, "•")


def formatar_resumo_do_dia(
    aulas: list[dict[str, str]], data_alvo: str | date | datetime | None
) -> str:
    """Monta a mensagem final da agenda do dia para WhatsApp."""
    data_referencia = _resolver_data_alvo(data_alvo)
    data_formatada = data_referencia.strftime("%d/%m/%Y")

    if not aulas:
        return formatar_mensagem_sem_aulas(data_referencia)

    aulas_ordenadas = ordenar_aulas_por_horario(aulas)
    linhas = [
        "🔵 *CecilIA | Agenda do Dia*",
        f"📅 {data_formatada}",
        "",
        "Olá! Organizei sua agenda de hoje com clareza para você seguir com tranquilidade 🩵",
        "",
    ]

    total_aulas = len(aulas_ordenadas)
    for indice, aula in enumerate(aulas_ordenadas, start=1):
        hora_inicio = (aula.get("hora_inicio") or "").strip()
        hora_fim = (aula.get("hora_fim") or "").strip()
        if not hora_inicio or not hora_fim:
            hora_inicio, hora_fim = _extrair_inicio_fim_horario(aula.get("horario") or "")

        if hora_inicio and hora_fim:
            horario_exibicao = f"{hora_inicio} às {hora_fim}"
        elif aula.get("horario"):
            horario_exibicao = (aula.get("horario") or "").replace("-", "às", 1)
        else:
            horario_exibicao = "Horário não informado"

        disciplina = _normalizar_nome_exibicao(aula.get("disciplina") or "")
        sala = normalizar_sala(aula.get("sala") or "")
        docente = _normalizar_nome_exibicao(aula.get("professor") or "")

        titulo_docente = obter_titulo_docente(docente)
        emoji_docente = _emoji_docente(titulo_docente)

        linhas.append(f"{_marcador_aula(indice)} *{horario_exibicao}*")
        linhas.append(f"📚 {disciplina}")
        linhas.append(f"📍 Sala: {sala}")
        linhas.append(f"{emoji_docente} {titulo_docente}: {docente}")

        if indice < total_aulas:
            linhas.append("")

    linhas.extend(
        [
            "",
            "Tenha uma excelente jornada de estudos ✨",
            "_CecilIA • apoio acadêmico Unisanta_",
        ]
    )

    return "\n".join(linhas)


def formatar_mensagem_sem_aulas(data_alvo: str | date | datetime | None) -> str:
    """Mensagem amigavel quando nao existem aulas para o dia."""
    data_referencia = _resolver_data_alvo(data_alvo)
    data_formatada = data_referencia.strftime("%d/%m/%Y")

    return "\n".join(
        [
            "🔵 *CecilIA | Agenda do Dia*",
            f"📅 {data_formatada}",
            "",
            "Olá! Hoje não encontrei aulas programadas para você ✅",
            "Que seu dia siga leve, organizado e produtivo 🩵",
            "",
            "_CecilIA • apoio acadêmico Unisanta_",
        ]
    )


def formatar_mensagem_erro() -> str:
    """Mensagem curta e elegante para falha de consulta."""
    return "\n".join(
        [
            "⚠️ *CecilIA | Atualização Acadêmica*",
            "Não consegui consultar o portal neste momento.",
            "Tente novamente em alguns minutos.",
            "",
            "_CecilIA • apoio acadêmico Unisanta_",
        ]
    )


def _gerar_mensagens_detalhadas(
    aulas: list[dict[str, str]],
    data_alvo: str | date | datetime | None,
) -> list[str]:
    """Modo detalhado opcional para testes internos."""
    aulas_do_dia = ordenar_aulas_por_horario(filtrar_aulas_do_dia(aulas, data_alvo))
    if not aulas_do_dia:
        return [formatar_mensagem_sem_aulas(data_alvo)]

    mensagens: list[str] = []
    for aula in aulas_do_dia:
        docente = _normalizar_nome_exibicao(aula.get("professor") or "")
        titulo_docente = obter_titulo_docente(docente)

        hora_inicio = (aula.get("hora_inicio") or "").strip()
        hora_fim = (aula.get("hora_fim") or "").strip()
        if not hora_inicio or not hora_fim:
            hora_inicio, hora_fim = _extrair_inicio_fim_horario(aula.get("horario") or "")

        horario_exibicao = "Horário não informado"
        if hora_inicio and hora_fim:
            horario_exibicao = f"{hora_inicio} às {hora_fim}"

        mensagens.append(
            "🔵 *CecilIA | Aula do Dia*\n"
            f"⏰ {horario_exibicao}\n"
            f"📚 {_normalizar_nome_exibicao(aula.get('disciplina') or '')}\n"
            f"📍 Sala: {normalizar_sala(aula.get('sala') or '')}\n"
            f"🧑‍🏫 {titulo_docente}: {docente}"
        )

    return mensagens


def gerar_mensagens_whatsapp(
    aulas: list[dict[str, str]],
    formato: str = "resumo_diario",
    data_alvo: str | date | datetime | None = None,
) -> list[str]:
    """Gera mensagens finais para WhatsApp com identidade da CecilIA."""
    formato_normalizado = (formato or "").strip().lower()

    if formato_normalizado == "detalhado":
        return _gerar_mensagens_detalhadas(aulas, data_alvo)

    aulas_do_dia = ordenar_aulas_por_horario(filtrar_aulas_do_dia(aulas, data_alvo))
    return [formatar_resumo_do_dia(aulas_do_dia, data_alvo)]
