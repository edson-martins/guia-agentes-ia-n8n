---
name: escalar-producao
description: Prepara um agente de IA no n8n para volume, cobrindo os gargalos do modelo síncrono, queue mode com Redis e workers, processamento assíncrono com callback e cache (semântico, de ferramentas e de respostas) sem vazar dados. Use quando o volume crescer, quando webhooks se perderem em picos, quando uma tarefa demorar mais que a espera de quem chama, ou ao configurar o n8n para produção.
---

# Escala em produção

Num desenho síncrono, cada requisição ocupa uma execução até terminar. Com volume, dois gargalos aparecem juntos: o limite de chamadas simultâneas ao LLM e o limite de execuções paralelas na plataforma. A latência sobe devagar e depois dispara perto da capacidade.

O queue mode resolve o segundo. O do LLM pede outras saídas: limite maior com o provedor, distribuir entre modelos ou provedores, cache para perguntas repetidas e fluxos que evitam chamadas desnecessárias.

## n8n em queue mode

| Peça | Configuração |
|---|---|
| Main process | Interface, APIs e distribuição dos jobs. Não executa os workflows de produção |
| Workers | Executam os workflows. Comece com 3 a 5 e ajuste pelas métricas |
| Redis | Fila de jobs. Standalone ou Cluster (o n8n não suporta Sentinel). Para alta disponibilidade, Cluster ou Redis gerenciado (`QUEUE_BULL_REDIS_CLUSTER_NODES`) |
| Banco | Postgres (SQLite não aguenta vários processos) |
| Chave | A mesma `N8N_ENCRYPTION_KEY` em todas as instâncias, senão os workers não leem as credenciais |
| Webhook process | Processo dedicado para muitos webhooks, com workers que acompanhem o ritmo (senão o gargalo só muda de lugar) |

## Processamento assíncrono com callback

Para operações que levam mais que a espera de quem chamou (em geral 30 a 60 s):

1. O webhook recebe, grava o job como `pending` e responde na hora `202 Accepted` com o `job_id`.
2. Dispara o worker com "esperar o sub-workflow" **desligado** (é isso que sustenta o padrão).
3. O worker processa, grava `completed` com o resultado e chama o callback, com novas tentativas.
4. Um endpoint de status permite consulta; o workflow de erro marca o job como `failed` para nada ficar pendente para sempre.
5. O callback é idempotente, com o `job_id` como chave.

## Cache

| Tipo | Uso | Cuidado |
|---|---|---|
| Semântico | Reaproveitar perguntas parecidas por embedding | Calibrar o limiar: "horário de sábado" e "de domingo" parecem iguais e não são |
| Resultado de ferramenta | Catálogo, FAQ, horários no Redis com TTL | TTL de acordo com a frequência de mudança |
| Resposta completa | Perguntas frequentes com resposta fixa, sem passar pelo LLM | Só respostas sem dado de cliente |

Nunca guarde em cache resposta com dado de um cliente (nome, pedido, agendamento): reaproveitada para outra pessoa, vira vazamento. Dados de cartão nunca em cache nem em log (PCI DSS); o CVV não pode ser guardado nem depois da autorização.

## Como responder

1. Volume atual e esperado, e onde está o gargalo hoje (LLM, execuções, banco, webhook).
2. Configuração recomendada do n8n (tabela acima adaptada) e os primeiros números de workers.
3. Quais fluxos viram assíncronos e o desenho do callback.
4. O que pode ir para cache, com TTL, e o que nunca pode.

## No livro

Capítulo 16 (gargalos, queue mode, assíncrono com callback, cache, PCI DSS). Padrões orientados a eventos: capítulo 8.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
