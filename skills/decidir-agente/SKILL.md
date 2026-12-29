---
name: decidir-agente
description: Decide se um problema pede um agente de IA, um pipeline com LLM, um workflow comum ou um script. Use antes de começar um projeto de agente, quando alguém perguntar "vale a pena fazer um agente para isso?", ou quando um agente parecer complexo demais para o que faz.
---

# Vale a pena construir um agente?

Agentes ocupam o topo de uma escada de autonomia. Cada degrau entrega mais decisão ao sistema e cobra mais em custo, teste e governança. Posicionar o problema no degrau errado é um dos erros mais caros em projetos de IA.

## A escada da autonomia

| Degrau | O que é | Quando basta |
|---|---|---|
| 1. Script | Passos fixos, sem linguagem natural | Regras cabem num fluxograma e não há exceções |
| 2. Workflow | Integra sistemas, caminho desenhado por uma pessoa | Integração com passos conhecidos |
| 3. LLM numa etapa | Classifica, extrai ou redige dentro de um fluxo fixo | Há linguagem natural, mas o fluxo é bem definido |
| 4. Agente | Escolhe ferramentas dentro de limites | O caminho não pode ser definido antes |
| 5. Vários agentes | Dividem o trabalho e se coordenam | O agente único mostrou limites (skill `single-ou-multiagente`) |

Suba um degrau só quando o anterior mostrar o limite.

## Os três critérios

O caso de uso precisa atender a pelo menos um. Se não atende a nenhum, fique num degrau abaixo.

1. **Decisão complexa e contextual.** Vários fatores interdependentes, julgamento sobre situações ambíguas, contexto implícito.
2. **Regras complexas demais ou instáveis.** Tantas exceções que manter as regras virou problema, ou elas mudam mais rápido do que dá para atualizar.
3. **Dados não estruturados como insumo principal.** Documentos, e-mails, conversas, laudos.

## Sinais de alerta

| Sinal | Por que atrapalha | Alternativa |
|---|---|---|
| Processo totalmente determinístico | O agente só soma latência e custo | Automação tradicional |
| Auditoria 100% determinística | A natureza estocástica do LLM vira desvantagem | Regras auditáveis; LLM só como apoio, decisão final humana |
| Latência crítica abaixo de 100 ms | Cada iteração com LLM leva de 1 a 5 s | Lógica tradicional no caminho crítico; LLM com cache e pré-cálculo |
| Equipe sem prática com IA em produção | Funciona na demo e falha em silêncio | Piloto supervisionado, com monitoramento e evals antes da autonomia |

Desconfie quando a motivação for parecer moderno. O padrão se repete: um script simples que rodava havia anos é trocado por uma orquestração complexa, e meses depois o script volta.

## Como conduzir

Faça as cinco perguntas de validação, uma de cada vez se a pessoa não tiver as respostas:

1. Como uma pessoa faz essa tarefa hoje, passo a passo? Se ninguém consegue descrever, o agente também não vai aprender.
2. Onde o processo demora, erra ou escala mal?
3. Qual erro é aceitável e qual é inaceitável? (Isso define os guardrails.)
4. Existem exemplos reais de execuções corretas para comparar o agente?
5. Quem vai monitorar o agente depois do deploy e como as instruções serão atualizadas?

## Resposta

1. **Degrau recomendado** e o motivo, ligado aos critérios e sinais acima.
2. **O que muda se subir um degrau** (custo, teste, governança).
3. **Se for agente:** comece em modo supervisionado, em que o agente sugere e uma pessoa aprova, até ter dados reais de acerto.
4. **Se a dúvida for de custo**, encaminhe para a skill `custo-roi`.

## No livro

Capítulo 3 (escada da autonomia, critérios, sinais de alerta, validação pré-desenvolvimento e exemplos de bons e maus candidatos).

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
