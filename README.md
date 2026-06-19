# Envio de mensagens via Z-API com contatos do Supabase

Script Python que lê contatos cadastrados em uma tabela do Supabase e envia, via Z-API
(WhatsApp), a mensagem `Olá, <nome_contato> tudo bem com você?` para até 3 contatos
(ou menos, se a tabela tiver menos de 3).

## Setup da tabela no Supabase

1. Crie um projeto gratuito em https://supabase.com.
2. No SQL Editor do projeto, execute:

   ```sql
   create table contatos (
     id bigint generated always as identity primary key,
     nome text not null,
     telefone text not null,
     created_at timestamptz default now()
   );

   insert into contatos (nome, telefone) values
     ('Maria', '5511999999999'),
     ('João', '5511988888888'),
     ('Ana', '5511977777777');
   ```

3. O campo `telefone` deve estar no formato aceito pela Z-API: código do país + DDD +
   número, somente dígitos (ex.: `5511999999999`).
4. Em **Project Settings > API**, copie a **URL do projeto** e a **API key** (`anon` ou
   `service_role`) — elas vão para `SUPABASE_URL` e `SUPABASE_KEY` no `.env`.

## Setup da Z-API

1. Crie uma conta gratuita em https://www.z-api.io e uma instância conectada ao WhatsApp
   (leia o QR Code com o WhatsApp que vai enviar as mensagens).
2. No painel da instância, copie o **Instance ID** e o **Token**, e em
   **Segurança da Conta** copie o **Client-Token**.

## Variáveis de ambiente

Copie `.env.example` para `.env` e preencha com os seus dados:

```
SUPABASE_URL=
SUPABASE_KEY=
SUPABASE_TABLE=contatos

ZAPI_INSTANCE_ID=
ZAPI_TOKEN=
ZAPI_CLIENT_TOKEN=
```

## Como rodar

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

O script busca até 3 contatos na tabela configurada, monta a mensagem personalizada para
cada um e envia via Z-API, registrando logs de sucesso/falha no terminal.

## Estrutura

- `main.py` — orquestra a leitura dos contatos no Supabase e o envio das mensagens.
- `zapi.py` — cliente HTTP minimalista para o endpoint `send-text` da Z-API.
- `requirements.txt` — dependências do projeto.
- `.env.example` — modelo das variáveis de ambiente necessárias.
