"""Canal real de envio pelo WhatsApp Web."""

from __future__ import annotations

from bot.whatsapp_web import enviar_mensagens_whatsapp_web
from config import (
    CHROME_FALLBACK_USER_DATA_DIR_WHATSAPP,
    WHATSAPP_TIMEOUT_LOGIN,
    WHATSAPP_WEB_URL,
)
from scraper.driver import criar_driver


class CanalWhatsAppWeb:
    """Canal de envio via WhatsApp Web com sessao persistente em um driver."""

    nome = "whatsapp_web"

    def __init__(
        self,
        url_base: str = WHATSAPP_WEB_URL,
        timeout_login: int = WHATSAPP_TIMEOUT_LOGIN,
    ) -> None:
        self.url_base = url_base
        self.timeout_login = timeout_login
        self._driver = None

    def _obter_driver(self):
        if self._driver is None:
            self._driver = criar_driver(
                caminho_fallback_personalizado=CHROME_FALLBACK_USER_DATA_DIR_WHATSAPP,
                permitir_sem_perfil=False,
            )
        return self._driver

    def enviar(self, destinatario: str, mensagem: str) -> dict[str, str | bool | list[str]]:
        driver = self._obter_driver()
        resultado = enviar_mensagens_whatsapp_web(
            driver=driver,
            mensagens=[mensagem],
            destinatario=destinatario,
            limite=1,
            url_base=self.url_base,
            timeout_login=self.timeout_login,
        )
        return {
            "enviado": bool(resultado.get("enviadas")),
            "destinatario": destinatario,
            "falhas": bool(resultado.get("falhas")),
            "erros": list(resultado.get("erros") or []),
        }

    def fechar(self) -> None:
        if self._driver is not None:
            self._driver.quit()
            self._driver = None
