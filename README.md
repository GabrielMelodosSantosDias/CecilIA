# CecilIA

A **CecilIA** e uma assistente academica inspirada na Unisanta.

Esta versao e um **MVP local funcional**: roda no seu computador com dados simulados, processa comandos, gera mensagens elegantes e simula envio no terminal.

## O que esta versao faz

- carrega dados mockados realistas de rotina universitaria;
- filtra aulas por dia e semana;
- ordena compromissos por horario;
- normaliza textos (disciplina, docente e sala);
- detecta conflitos de grade;
- detecta mudancas de grade (nova/removida/sala/horario);
- evita envio duplicado de resumo diario;
- responde comandos no terminal com mensagens no estilo CecilIA.

## Estrutura

```text
cecilia/
|-- main.py
|-- config.py
|-- scraper/
|   |-- driver.py
|   |-- login.py
|   |-- grade.py
|   |-- provas.py
|   |-- avisos.py
|   `-- mock_data.py
|-- core/
|   |-- filtros.py
|   |-- ordenacao.py
|   |-- normalizacao.py
|   |-- comparador.py
|   |-- validacao.py
|   `-- templates.py
|-- bot/
|   |-- comandos.py
|   |-- formatador.py
|   |-- notificacoes.py
|   `-- whatsapp.py
|-- database/
|   |-- modelos.py
|   |-- repositorio.py
|   `-- controle_envio.py
|-- scheduler/
|   `-- tarefas.py
|-- logs/
`-- tests/
```

## Como rodar

1. Criar ambiente virtual:

```bash
py -m venv .venv
.venv\Scripts\activate
```

2. Instalar dependencias:

```bash
pip install -r requirements-dev.txt
```

3. Criar `.env`:

```bash
copy .env.example .env
```

4. Garantir no `.env`:

```env
MODO_SIMULADO=true
SIMULAR_ENVIO=true
```

5. Rodar:

```bash
python main.py
```

## Comandos disponiveis

- `/hoje`
- `/amanha`
- `/semana`
- `/proxima`
- `/provas`
- `/ajuda`
- `/sair`

## Exemplo rapido

```bash
python main.py --comando /hoje
python main.py --comando /provas
```

## Qualidade

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1 -ComCobertura
```

## Evolucao para WhatsApp real

Quando tiver numero/API dedicada:

1. manter `bot/formatador.py` e `core/templates.py` como estao;
2. trocar apenas `bot/whatsapp.py` por integracao real;
3. manter `main.py` e `bot/notificacoes.py` com mesma interface de envio;
4. migrar gradualmente de `scraper/mock_data.py` para coleta real do portal.
