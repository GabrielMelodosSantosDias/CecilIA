# ADR 0002 - Persistencia em SQLite

- **Status:** Aprovado
- **Contexto:** JSON era simples, mas limitava consulta historica, auditoria e deduplicacao temporal.
- **Decisao:** Migrar snapshots e historico para `SQLite` em `database/cecilia.db`.
- **Consequencias:** Melhor rastreabilidade, base preparada para multiusuario e consultas futuras.
