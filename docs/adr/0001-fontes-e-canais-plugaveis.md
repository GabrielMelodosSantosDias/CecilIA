# ADR 0001 - Fontes e canais plugaveis

- **Status:** Aprovado
- **Contexto:** Era necessario evoluir de mock para portal real e de terminal para WhatsApp sem reescrever o fluxo principal.
- **Decisao:** Introduzir contratos `FonteDados` e `CanalMensagem` com factories.
- **Consequencias:** Fluxo principal desacoplado, menor risco de retrabalho, testes mais simples por mock/fake.
