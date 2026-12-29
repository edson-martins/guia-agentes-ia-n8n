---
name: single-ou-multiagente
description: Decide entre um agente único e um sistema multiagente, escolhe o padrão (Manager, handoff entre agentes, Blackboard) e aponta as armadilhas. Use quando a pessoa quiser dividir um agente em vários, revisar uma arquitetura multiagente, ou quando o agente único começar a errar ferramentas e a crescer demais.
---

# Agente único ou vários agentes?

A maioria dos casos de uso empresariais se resolve com um agente único, com as ferramentas certas e instruções bem estruturadas. A complexidade de vários agentes (latência de comunicação, depuração difícil, custo de coordenação) raramente se paga antes de o agente único mostrar o limite com dados.

## Sinais de que o agente único chegou ao limite

- O prompt passa de 3.000 a 4.000 palavras e ainda há casos importantes descobertos.
- Mais de 15 a 20 ferramentas com sobreposição, e a seleção errada de ferramenta é frequente.
- Tarefas que deveriam rodar em paralelo rodam em sequência por limite da arquitetura.
- Partes do trabalho pedem competências muito distintas (triagem e especialista técnico não deveriam dividir o mesmo prompt).
- Um modelo caro para tudo torna o caso de uso inviável.

**Dois ou mais sinais ao mesmo tempo** justificam considerar a transição. Um sinal só pede ajuste no agente atual.

## Padrões

| Padrão | Como funciona | Quando usar |
|---|---|---|
| Manager | Um agente central chama especialistas como ferramentas e sintetiza | Uma entidade controla a conversa; subtarefas independentes; resultado pede síntese |
| Handoff entre agentes | Pares; cada um reconhece o limite do próprio escopo e transfere com contexto | Atendimento com departamentos (triagem, suporte, vendas, financeiro) |
| Blackboard | Agentes contribuem num estado compartilhado | Problema que se resolve por contribuições sobre um mesmo quadro |

No handoff, guarde qual agente está ativo e o estado da sessão. Em volume alto, prefira Redis com o ID da sessão como chave (`sessao:{id}`) e TTL, no lugar de uma tabela consultada a cada mensagem.

## Armadilhas e o que exigir

| Armadilha | Exigência no design |
|---|---|
| Propagação de erro | Validação explícita da saída entre agentes |
| Loop de handoff | Número máximo de handoffs por sessão |
| Perda de contexto na transferência | Passar o contexto de forma explícita; nunca presumir que o próximo agente sabe |
| Custo acumulado de LLM | Medir custo por interação antes e depois da divisão |
| Depuração difícil | Logs e traces que mostrem qual agente decidiu o quê |

## Como responder

1. Conte os sinais presentes, com a evidência (tamanho do prompt, número de ferramentas, erros de seleção).
2. Recomende: manter o agente único (com o ajuste que resolve o sinal), ou dividir, dizendo qual padrão e quais agentes.
3. Se dividir, liste as exigências da tabela de armadilhas para o caso.
4. Lembre o primeiro critério do Teste dos 6 Meses: cada agente novo é mais um prompt para manter, mais um ponto de falha e mais uma conta de LLM.

## No livro

Seção 6.5 (sinais), capítulo 7 (padrões Manager, handoff e Blackboard, e armadilhas em 7.5). Workflow `multi-agent-manager.json` no repositório do livro.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
