"""Controle de duplicidade de envios por hash de mensagem."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path


class ControleEnvio:
    """Armazena hashes de mensagens enviadas por chave lógica."""

    def __init__(self, caminho_arquivo: str = "database/controle_envio.json") -> None:
        self.caminho = Path(caminho_arquivo)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)

    def _carregar(self) -> dict[str, dict[str, str]]:
        if not self.caminho.exists():
            return {}

        try:
            return json.loads(self.caminho.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _salvar(self, dados: dict[str, dict[str, str]]) -> None:
        self.caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")

    @staticmethod
    def _hash_mensagem(mensagem: str) -> str:
        return hashlib.sha256((mensagem or "").encode("utf-8")).hexdigest()

    def ja_enviado(self, chave: str, mensagem: str) -> bool:
        """Informa se a mesma mensagem ja foi enviada para a chave."""
        dados = self._carregar()
        registro = dados.get(chave)
        if not registro:
            return False
        return registro.get("hash") == self._hash_mensagem(mensagem)

    def registrar_envio(self, chave: str, mensagem: str) -> None:
        """Registra hash e timestamp da mensagem enviada."""
        dados = self._carregar()
        dados[chave] = {
            "hash": self._hash_mensagem(mensagem),
            "enviado_em": datetime.now().isoformat(timespec="seconds"),
        }
        self._salvar(dados)
