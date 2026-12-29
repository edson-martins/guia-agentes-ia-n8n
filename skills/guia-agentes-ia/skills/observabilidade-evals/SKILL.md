---
name: observabilidade-evals
description: Monta a observabilidade e a avaliação de um agente de IA, cobrindo logs estruturados, métricas de qualidade, operação e segurança, traces, golden dataset, casos adversariais e de regressão, LLM como juiz e gate de qualidade no deploy. Use quando a pessoa quiser medir se o agente está bom, montar evals, definir métricas ou impedir que uma mudança de prompt piore o agente.
---

# Observabilidade e evals

Sem observabilidade, o agente pode estar funcionando bem ou em queda livre, e ninguém tem como saber.

## A tríade

| Dimensão | O que registrar |
|---|---|
| Logs estruturados (JSON) | Mensagem recebida, ferramentas chamadas com parâmetros e resultado, decisões do modelo, resposta, handoffs. Nunca dado de cartão |
| Métricas | Latência por etapa, sucesso por tipo de pedido, handoff, custo por interação, iterações por sessão |
| Traces | O caminho de ponta a ponta de cada execução: entrada, cada ferramenta, cada decisão, resposta |

## Métricas que valem para quase todo agente

- **Qualidade:** taxa de resolução sem handoff, handoff por categoria, satisfação pós-interação.
- **Operação:** latência p50, p95 e p99 (o p99 mostra os piores casos), erro por componente (LLM, cada ferramenta, cada integração), custo por interação (tokens × preço + ferramentas).
- **Segurança:** entradas bloqueadas por guardrail, tentativas de prompt injection detectadas.

No n8n, o AI Agent pode fazer várias chamadas ao LLM numa interação. Grave por execução as iterações e os tokens consumidos.

## Evals

Evals são os testes unitários e de integração do agente. Rode antes de qualquer mudança de prompt, ferramenta ou modelo.

1. **Golden dataset:** interações reais com o comportamento correto conhecido.
2. **Adversariais:** prompt injection, fora do escopo, entrada malformada.
3. **Casos-limite:** quem não escreve bem em português, pedidos ambíguos, informações contraditórias.
4. **Regressão:** casos em que o agente já falhou, para a correção continuar valendo.

## Pipeline de avaliação (como no livro)

1. Gatilho semanal, ou webhook chamado pelo CI/CD a cada mudança.
2. Carrega só os casos `ativo = true` (o conjunto evolui com controle).
3. Chama o agente com um `session_id` novo por caso e por execução, para nenhum caso herdar memória.
4. **LLM como juiz**, mais capaz que o agente, com nota de 0 a 5, critérios claros, temperatura 0 e saída JSON. Basic LLM Chain basta, porque o juiz não usa ferramentas.
5. Calcula a média e a taxa de aprovação (nota ≥ 4).
6. **Gate:** abaixo de 90%, avisa a equipe e faz a execução falhar, o que interrompe o deploy.

Antes de confiar no juiz, compare as notas dele com as de uma pessoa numa amostra, e só passe a confiar quando concordarem na maioria das vezes.

## Como responder

1. Lista de eventos a registrar e o formato do log (campos do JSON).
2. Painel mínimo: as métricas acima com a meta de cada uma para o caso.
3. Proposta do conjunto de evals: de 20 a 30 casos iniciais divididos nos quatro tipos, com exemplos escritos para o domínio da pessoa.
4. O pipeline de avaliação adaptado (gatilho, juiz, limite do gate).

## No livro

Capítulo 15 (tríade, métricas, evals e o pipeline no n8n, workflow `avaliacao-pipeline.json`). Registro de tokens e iterações: seção 9.3.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
