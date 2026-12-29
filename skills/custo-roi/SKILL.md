---
name: custo-roi
description: Estima o custo de um agente de IA (inferência, infraestrutura, APIs, operação), aponta as otimizações em ordem e monta o modelo de ROI com cenários pessimista, realista e otimista. Use quando a pessoa perguntar quanto o agente custa, se ele se paga, como reduzir a conta do LLM ou como justificar o investimento.
---

# Custo e ROI

Agentes podem dar retorno expressivo e também custos inesperados quando a disciplina financeira não começa no design.

## De onde vem o custo

| Grupo | O que entra | Observação |
|---|---|---|
| Inferência de LLM | Tokens de entrada e saída × iterações | O mais variável e, em alto volume, muitas vezes o maior |
| Infraestrutura | n8n (cloud ou servidor), banco, Redis, mensageria | Mais previsível, cresce com o volume |
| APIs externas | CRM, calendário, pagamentos; no WhatsApp, as mensagens de template cobradas pela Meta | Decida antes de fechar o preço se esse custo é absorvido ou repassado |
| Operação | Tempo da equipe para monitorar, ajustar prompts, avaliar e resolver incidentes | O mais subestimado, principalmente nos primeiros meses |

## Otimização, nesta ordem

1. **Meça primeiro.** Tokens e chamadas por tipo de interação.
2. **Ache os três casos mais caros.** Poucos tipos de interação costumam concentrar a maior parte do custo.
3. **Modelo menor onde der.** O mais simples que atinge a qualidade em cada subtarefa (modelo leve na triagem, principal só quando precisa). A diferença entre categorias de modelo pode ser de 10 a 100 vezes.
4. **Cache** de APIs externas e de respostas frequentes, sem dado de cliente.
5. **Prompts enxutos.** Cada palavra do prompt de sistema é paga em toda interação.
6. **Prompt caching do provedor** para a parte fixa do prompt. A Anthropic divulga redução de até 90% no custo e até 85% na latência em prompts longos.

Referências do livro (estimativas sobre a parte do custo afetada, que não se somam): cache de respostas frequentes 40–70%; modelo menor em subtarefas 60–90%; otimização de prompts 10–30%; cache de APIs externas 20–50%; menos iterações por sessão 20–40%.

## Modelo de ROI

Compare o custo total de propriedade (os quatro grupos) com benefícios mensuráveis:

- horas de trabalho substituídas ou aumentadas × custo da hora;
- capacidade a mais sem custo linear (a interação extra custa perto da inferência e das APIs que usa);
- tempo de resposta e satisfação melhores, que reduzem churn;
- terceirização de atendimento reduzida.

Premissas conservadoras para começar: alguns meses de estabilização, supervisão humana intensa no início (com o custo dela) e deflexão modesta no primeiro ano, como 40% a 60%. Mais importante que os números iniciais é testar três cenários, para a decisão não depender de um número só.

**Refaça a conta no sexto mês.** O piloto passou da estabilização e os números deixaram de ser estimativa. Se o valor gerado continua acima do custo de operar, contando as pessoas que cuidam do agente, o projeto se sustenta.

## Como responder

1. Pergunte o que faltar: volume mensal, tokens médios por interação (ou o tamanho do prompt e das respostas), modelos, iterações, ferramentas pagas, horas da equipe.
2. Monte a conta em tabela, com fórmulas explícitas e as premissas marcadas. Use os preços atuais do provedor informados pela pessoa ou verificados na fonte; não invente preço.
3. Liste as otimizações aplicáveis em ordem de esforço e retorno.
4. ROI em três cenários e o ponto de equilíbrio.
5. Se fizer sentido, entregue a planilha.

## No livro

Capítulo 17 (composição, otimização com a Tabela 17.1, modelo de ROI e a conta do sexto mês). Modelos em camadas: seção 4.2. Cache: seção 16.4.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
