---
name: resiliencia
description: Projeta ou revisa como um agente de IA se comporta quando algo falha, cobrindo categorias de falha, retry com backoff e jitter, circuit breaker, degradação controlada, workflow de erro, estado pending e idempotência. Use quando a pessoa perguntar o que acontece se uma API cair, ao tratar erros e retries, ou ao preparar um agente para produção.
---

# Resiliência

Agentes em produção falham. APIs caem, o LLM devolve coisa estranha, a rede oscila, dados chegam corrompidos. A pergunta útil é como o sistema se comporta quando a falha acontece.

## Categorias de falha

| Categoria | Exemplos | Estratégia |
|---|---|---|
| Infraestrutura | API fora, timeout, banco indisponível | Retry com backoff e circuit breaker |
| Modelo | Resposta malformada, recusa, loop | Fallback para outro modelo ou pessoa |
| Lógica | Decisão errada por interpretação | Evals e revisão humana (a mais difícil: o sistema não sabe que errou) |
| Dados | Inconsistentes, duplicados, corrompidos | Validação antes de processar |
| Segurança | Prompt injection, abuso, acesso indevido | Guardrails e monitoramento |

## Retry com backoff exponencial

Quatro elementos: atraso inicial (ex.: 1 s), fator multiplicador (ex.: 2x), **jitter** aleatório e limite de tentativas e de atraso total. Fórmula do livro: `min(2^(tentativa−1) × 1000, 30000) + aleatório(0..500)` ms.

- Sem jitter, as execuções que falharam juntas tentam de novo no mesmo instante e derrubam o serviço de vez (efeito manada).
- Repita **só** erros temporários: timeout, 429 e 5xx. Os demais 4xx não melhoram com nova tentativa.
- Uma lógica só de retry: com error handler fazendo backoff, deixe `retryOnFail: false` no nó HTTP.
- Limite as tentativas (no livro: 4 de retry e 2 de fallback) para não entrar em ciclo infinito.

## Circuit breaker

Depois de N falhas seguidas, abre o circuito: novas chamadas recebem na hora "serviço indisponível" por um período, e só então o sistema testa de novo. No n8n, um contador de falhas no Redis resolve. Pense no cálculo de frete numa Black Friday: um serviço lento derruba o checkout inteiro se continuar recebendo chamadas.

## Degradação controlada

Quando uma parte não crítica falha, o agente continua com capacidade reduzida:

- busca de histórico fora: responde sem o histórico e avisa que pode precisar confirmar algo;
- modelo principal fora: muda para um modelo de fallback;
- CRM fora: grava a conversa numa fila de pendências para sincronizar depois.

Em nenhum caso o usuário fica sem resposta. Documente e teste cada modo de degradação: um sistema que degrada em silêncio é mais perigoso que um que falha claramente. O teste mais barato é derrubar cada dependência de propósito num ambiente de teste.

## No n8n

- **Workflow de erro** centralizado: Workflow Settings → Error Workflow apontando para um fluxo com Error Trigger, que busca o input original pela API do n8n, classifica o erro (timeout e rate limit → retry; erro de LLM → fallback; erro de banco → alerta), aplica o backoff, reexecuta com o contador incrementado e, quando não dá, avisa a equipe e responde ao usuário.
- **Estado pending** no banco para operações críticas que falharam, para retomada ou revisão manual.
- **Timeout** no HTTP Request e no workflow.
- **Idempotência**: processar o mesmo evento duas vezes dá o mesmo resultado. Para webhooks (o WhatsApp reenvia se não recebe confirmação a tempo), grave o ID do evento no Redis com `SET NX` e TTL de algumas horas; se a gravação for recusada, o evento já foi processado. Callbacks usam o `job_id` como chave.

## Como revisar

1. Liste as dependências do agente (LLM, APIs, banco, canal) e, para cada uma, o que o usuário vê quando ela cai hoje.
2. Marque o que existe: workflow de erro, retry só em erro temporário, jitter, limite, circuit breaker, fallback, pending, timeout, idempotência.
3. Proponha o que falta, com a configuração do nó ou o trecho de código.
4. Se houver workflows, rode o revisor:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" caminho/dos/workflows
```

## No livro

Capítulo 14 (categorias, backoff, circuit breaker, degradação), seção 10.4 (error handler no n8n, workflow `error-handler-backoff.json`), seção 8.5 (idempotência) e Template A.4.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
