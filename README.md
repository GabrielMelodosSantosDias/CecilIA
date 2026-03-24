# CecilIA

A **CecilIA** e uma assistente academica inspirada na Unisanta.

Este projeto esta em uma fase **MVP local funcional** com dados simulados, arquitetura modular plugavel e fluxo pronto para evoluir para portal real e WhatsApp real.

## Principais capacidades

- coleta de dados por fonte configuravel (`mock` ou `portal`);
- coleta opcional de **todos os cursos** no portal (`PORTAL_COLETAR_TODOS_CURSOS=true`);
- processamento academico (filtros, ordenacao, normalizacao, comparacao e validacao);
- comandos no terminal com linguagem elegante da CecilIA;
- envio por canal configuravel (`terminal`, `whatsapp_stub` ou `whatsapp_web`);
- envio para **multiplos destinos** (aluno + extras + grupos);
- deduplicacao por tipo de mensagem e janela temporal;
- persistencia principal em SQLite para snapshots e historico.

## Arquitetura

```text
cecilia/
|-- main.py
|-- config.py
|-- sources/
|   |-- base.py
|   |-- mock.py
|   |-- portal.py
|   `-- factory.py
|-- channels/
|   |-- base.py
|   |-- terminal.py
|   |-- whatsapp_stub.py
|   |-- whatsapp_web.py
|   `-- factory.py
|-- scraper/
|   |-- grade.py
|   |-- provas.py
|   |-- avisos.py
|   |-- cursos.py
|   `-- mock_data.py
|-- core/
|   |-- filtros.py
|   |-- ordenacao.py
|   |-- normalizacao.py
|   |-- comparador.py
|   |-- validacao.py
|   |-- templates.py
|   `-- logging_utils.py
|-- bot/
|   |-- comandos.py
|   |-- formatador.py
|   |-- notificacoes.py
|   `-- whatsapp.py
|-- database/
|   |-- modelos.py
|   |-- repositorio.py
|   `-- controle_envio.py
|-- docs/
|   |-- architecture.md
|   `-- adr/
|       |-- 0001-fontes-e-canais-plugaveis.md
|       |-- 0002-persistencia-sqlite.md
|       `-- 0003-deduplicacao-por-janela.md
`-- tests/
```

Diagrama tecnico: [docs/architecture.md](docs/architecture.md)

## Configuracao rapida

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
FONTE_DADOS=mock
CANAL_SAIDA=terminal
SIMULAR_ENVIO=true
BANCO_DADOS_PATH=database/cecilia.db
PORTAL_COLETAR_TODOS_CURSOS=false
PORTAL_CURSOS_ALVO=*
DESTINATARIOS_EXTRA=
DESTINATARIOS_GRUPOS=
```

Exemplo para grupos de sala:

```env
CANAL_SAIDA=whatsapp_web
HEADLESS=false
DESTINATARIOS_GRUPOS=Engenharia Noturno 2026,Projeto Integrador - Turma A
```

Modo seguro (sem envio real no WhatsApp):

```env
CANAL_SAIDA=whatsapp_web
SIMULAR_ENVIO=true
```

Envio real no WhatsApp Web:

```env
CANAL_SAIDA=whatsapp_web
SIMULAR_ENVIO=false
HEADLESS=false
```

Perfil de navegador dedicado ao WhatsApp (opcional, recomendado para evitar conflito):

```env
CHROME_FALLBACK_USER_DATA_DIR_WHATSAPP=.chrome-cecilia-profile
```

Controle de alertas no agendado:

```env
ENVIAR_ALERTAS_AGENDADOS=false
```

`false`: envia apenas o resumo principal (recomendado).
`true`: envia tambem alertas de alteracao/conflito antes do resumo.

## Como executar

Modo interativo (recomendado):

```bash
python main.py
```

Comando unico:

```bash
python main.py comando /hoje
python main.py comando /provas
```

Compatibilidade:

```bash
python main.py --comando /semana
```

### WhatsApp Web via Node.js (bootstrap)

Instalar dependencias Node:

```bash
npm install
```

Iniciar o bot WhatsApp (usa `index.js` + ponte `bridge_whatsapp.py`):

```bash
node index.js
```

O bootstrap Node:

- exibe QR code no terminal;
- confirma quando o cliente conecta;
- mantém sessao local com `LocalAuth` (sem exigir QR em todo start);
- encaminha comandos recebidos no WhatsApp para a logica existente da CecilIA.

Agendador pronto (execucao continua):

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\iniciar_automatico.ps1 -Horarios "17:00" -Canal "whatsapp_web" -Fonte "portal" -Simulacao
```

Comandos disponiveis:

- `/hoje`
- `/amanha`
- `/semana`
- `/proxima`
- `/provas`
- `/ajuda`
- `/sair`

## Qualidade

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1 -ComCobertura
```

## Roadmap tecnico

1. Aumentar robustez do seletor de troca de curso para todos os layouts do portal.
2. Confirmacao de envio no WhatsApp Web por leitura de status da bolha.
3. Multiusuario com perfil por aluno no SQLite.
4. API HTTP opcional para painel web.

## Decisoes arquiteturais (ADRs)

- [0001 - Fontes e canais plugaveis](docs/adr/0001-fontes-e-canais-plugaveis.md)
- [0002 - Persistencia em SQLite](docs/adr/0002-persistencia-sqlite.md)
- [0003 - Deduplicacao por janela](docs/adr/0003-deduplicacao-por-janela.md)
