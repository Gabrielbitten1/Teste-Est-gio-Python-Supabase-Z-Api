"""Cliente HTTP minimalista para o endpoint de envio de texto da Z-API."""

import requests

ZAPI_BASE_URL = "https://api.z-api.io"
TIMEOUT_SEGUNDOS = 15


def enviar_mensagem(
    instance_id: str,
    token: str,
    client_token: str,
    telefone: str,
    mensagem: str,
) -> dict:
    """Envia uma mensagem de texto via WhatsApp usando a Z-API.

    Lança requests.HTTPError se a Z-API responder com status de erro.
    """
    url = f"{ZAPI_BASE_URL}/instances/{instance_id}/token/{token}/send-text"
    headers = {"Client-Token": client_token}
    payload = {"phone": telefone, "message": mensagem}

    resposta = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT_SEGUNDOS)
    resposta.raise_for_status()
    return resposta.json()
