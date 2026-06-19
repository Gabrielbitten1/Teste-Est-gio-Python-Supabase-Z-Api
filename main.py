"""Lê contatos cadastrados no Supabase e envia uma mensagem personalizada
para cada um via Z-API (WhatsApp).
"""

import logging
import os
import sys

from dotenv import load_dotenv
from supabase import create_client

import zapi

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

MAX_CONTATOS = 3


def carregar_contatos(supabase_url: str, supabase_key: str, tabela: str) -> list[dict]:
    client = create_client(supabase_url, supabase_key)
    resposta = (
        client.table(tabela)
        .select("nome, telefone")
        .limit(MAX_CONTATOS)
        .execute()
    )
    return resposta.data or []


def main() -> int:
    load_dotenv()

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    tabela = os.getenv("SUPABASE_TABLE", "contatos")

    instance_id = os.getenv("ZAPI_INSTANCE_ID")
    token = os.getenv("ZAPI_TOKEN")
    client_token = os.getenv("ZAPI_CLIENT_TOKEN")

    obrigatorias = {
        "SUPABASE_URL": supabase_url,
        "SUPABASE_KEY": supabase_key,
        "ZAPI_INSTANCE_ID": instance_id,
        "ZAPI_TOKEN": token,
        "ZAPI_CLIENT_TOKEN": client_token,
    }
    faltando = [nome for nome, valor in obrigatorias.items() if not valor]
    if faltando:
        logger.error("Variáveis de ambiente faltando: %s", ", ".join(faltando))
        return 1

    try:
        contatos = carregar_contatos(supabase_url, supabase_key, tabela)
    except Exception:
        logger.exception("Falha ao buscar contatos no Supabase (tabela '%s')", tabela)
        return 1

    if not contatos:
        logger.warning("Nenhum contato encontrado na tabela '%s'", tabela)
        return 0

    contatos = contatos[:MAX_CONTATOS]
    logger.info("Enviando mensagens para %d contato(s)", len(contatos))

    falhas = 0
    for contato in contatos:
        nome = contato.get("nome")
        telefone = contato.get("telefone")
        if not nome or not telefone:
            logger.warning("Contato inválido, pulando: %s", contato)
            falhas += 1
            continue

        mensagem = f"Olá, {nome} tudo bem com você?"
        try:
            zapi.enviar_mensagem(
                instance_id=instance_id,
                token=token,
                client_token=client_token,
                telefone=telefone,
                mensagem=mensagem,
            )
            logger.info("Mensagem enviada para %s (%s)", nome, telefone)
        except Exception:
            logger.exception("Falha ao enviar mensagem para %s (%s)", nome, telefone)
            falhas += 1

    if falhas:
        logger.warning("%d de %d mensagens falharam", falhas, len(contatos))
        return 1

    logger.info("Todas as mensagens foram enviadas com sucesso")
    return 0


if __name__ == "__main__":
    sys.exit(main())
