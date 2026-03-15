# CecilIA

A **CecilIA** e uma assistente academica inspirada na Unisanta. O projeto consulta o portal do aluno, organiza dados academicos e gera mensagens elegantes para acompanhamento diario.

Nesta etapa, a base esta pronta para evoluir para integracao real com WhatsApp, mantendo por enquanto envio simulado no terminal.

## Objetivo atual

- coletar grade, provas e avisos;
- normalizar e validar informacoes;
- filtrar aulas por dia e ordenar por horario;
- gerar mensagens claras e consistentes;
- detectar mudancas e conflitos de grade;
- evitar envio duplicado;
- simular comandos do bot;
- manter pipeline de qualidade automatizada.

## Arquitetura

```text
cecilia/
|-- main.py
|-- config.py
|-- scraper/
|   |-- driver.py
|   |-- login.py
|   |-- grade.py
|   |-- provas.py
|   `-- avisos.py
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
|-- tests/
|-- scripts/
|-- .github/workflows/ci.yml
|-- pyproject.toml
|-- requirements.txt
`-- requirements-dev.txt
```

## Papel dos modulos

### scraper
Coleta dados do portal academico.

### core
Camada de regras de negocio: filtros, ordenacao, normalizacao, comparacoes e templates.

### bot
Camada de comunicacao: comandos, formatacao de mensagem, notificacoes e canal de envio.

### database
Persistencia local de snapshots, historico e deduplicacao por hash.

### scheduler
Agendamento de execucoes futuras em horarios definidos.

## Configuracao inicial

1. Criar e ativar ambiente virtual:

```bash
py -m venv .venv
.venv\Scripts\activate
```

2. Instalar dependencias:

```bash
pip install -r requirements-dev.txt
```

3. Criar arquivo de ambiente:

```bash
copy .env.example .env
```

4. Preencher no `.env` (minimo):

- `PORTAL_URL`
- `PORTAL_USER`
- `PORTAL_PASSWORD`

## Execucao da aplicacao

### Fluxo principal

```bash
py main.py
```

### Comandos simulados

```bash
py main.py --comando /hoje
py main.py --comando /amanha
py main.py --comando /semana
py main.py --comando /proxima --hora-atual 18:30
py main.py --comando /provas
py main.py --comando /ajuda
```

### Modo agendado

No `.env`:

```env
MODO_EXECUCAO=scheduler
SCHEDULER_ENABLED=true
HORARIOS_AGENDADOS=17:00
```

Depois:

```bash
py main.py
```

## Qualidade e automacao

### Rodar validacao completa

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1
```

### Rodar validacao com cobertura

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\check.ps1 -ComCobertura
```

### Formatar codigo

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\format.ps1
```

### Configurar pre-commit

```bash
powershell -ExecutionPolicy Bypass -File .\scripts\precommit.ps1
```

Observacao: esse passo exige Git instalado e repositorio inicializado.

## CI no GitHub Actions

Workflow: `.github/workflows/ci.yml`

Pipeline automatica em push e pull request:

- instala dependencias de desenvolvimento;
- compila modulos Python;
- executa Ruff (lint minimo de consistencia);
- executa testes em Python 3.11, 3.12 e 3.13;
- gera artifact de cobertura na execucao Python 3.13.

## Governanca de repositorio

Arquivos de suporte adicionados:

- `.github/dependabot.yml` para atualizacao automatica de dependencias;
- `.github/ISSUE_TEMPLATE/` para abertura padronizada de bugs e features;
- `.github/PULL_REQUEST_TEMPLATE.md` para revisao consistente de PRs.

## Estrategias implementadas

### Deteccao de mudancas
Compara estado antigo vs novo e detecta:

- novas aulas;
- aulas removidas;
- mudanca de sala;
- mudanca de horario.

### Controle de duplicidade
Usa hash da mensagem por chave logica e destinatario:

- evita reenvio automatico duplicado;
- preserva resposta de comandos manuais.

## Status

Fase atual: **MVP arquitetural robusto**, pronto para evolucao para bot real.

- [x] Base modular completa
- [x] Scraping de grade
- [x] Filtro por dia e ordenacao por horario
- [x] Templates de mensagem
- [x] Deteccao de mudancas e conflitos
- [x] Controle de duplicidade
- [x] Simulacao de comandos
- [x] Suite de testes automatizados
- [x] Pipeline CI com GitHub Actions
