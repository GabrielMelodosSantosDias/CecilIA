"""Canal de envio para terminal local (simulado)."""

from __future__ import annotations

from channels.base import CanalMensagem


def _imprimir_seguro(texto: str) -> None:
    try:
        print(texto)
    except UnicodeEncodeError:
        print((texto or "").encode("cp1252", errors="replace").decode("cp1252"))


class CanalTerminal(CanalMensagem):
    """Canal que simula envio no terminal."""

    nome = "terminal"

    def enviar(self, destinatario: str, mensagem: str) -> dict[str, str | bool]:
        destino = destinatario or "destinatario_nao_informado"

        _imprimir_seguro("\n================ MENSAGEM SIMULADA ================")
        _imprimir_seguro(f"Destino: {destino}")
        _imprimir_seguro("---------------------------------------------------")
        _imprimir_seguro(mensagem or "")
        _imprimir_seguro("===================================================\n")

        return {"enviado": True, "destinatario": destino}
