"""Canal de envio simulado para futura integracao com WhatsApp real."""

from __future__ import annotations


def enviar_mensagem(destinatario: str, mensagem: str) -> dict[str, str | bool]:
    """Simula envio de mensagem, exibindo conteudo no terminal."""
    destino = destinatario or "destinatario_nao_informado"

    print("\n================ MENSAGEM SIMULADA ================")
    print(f"Destino: {destino}")
    print("---------------------------------------------------")
    try:
        print(mensagem)
    except UnicodeEncodeError:
        texto_seguro = (mensagem or "").encode("cp1252", errors="replace").decode("cp1252")
        print(texto_seguro)
    print("===================================================\n")

    return {
        "enviado": True,
        "destinatario": destino,
    }
