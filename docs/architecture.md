# Arquitetura CecilIA

## Visao geral

```mermaid
flowchart LR
    CLI["CLI main.py"] --> APP["Orquestrador"]
    APP --> FONTE["FonteDados (mock/portal)"]
    FONTE --> CURSOS["Troca de curso (opcional)"]
    APP --> CORE["Regras de negocio (core)"]
    CORE --> MSG["Templates e formatacao"]
    APP --> NOTIF["GerenciadorNotificacoes"]
    NOTIF --> CANAL["CanalMensagem (terminal/whatsapp_stub/whatsapp_web)"]
    APP --> AGEND["Scheduler (opcional)"]
    APP --> REPO["RepositorioAcademico (SQLite)"]
    NOTIF --> CTRL["ControleEnvio (SQLite + janela temporal)"]
```

## Camadas

- `sources/`: coleta de dados por adaptador.
- `scraper/cursos.py`: suporte a troca/coleta de multiplos cursos no portal.
- `core/`: normalizacao, filtros, ordenacao, validacao e comparacao.
- `bot/`: comandos e notificacao.
- `channels/`: envio desacoplado por canal e destinos (aluno + grupos).
- `database/`: snapshots, historico e deduplicacao.
- `scheduler/`: disparo automatico em horarios definidos.
