# ADR 0003 - Deduplicacao por janela temporal

- **Status:** Aprovado
- **Contexto:** Bloqueio apenas por hash+chave nao controlava frequencia por tipo de mensagem.
- **Decisao:** Implementar regras de janela por tipo (`resumo_dia`, `conflitos`, `erro`, etc.).
- **Consequencias:** Menos ruido para usuario final e maior previsibilidade de notificacao.
