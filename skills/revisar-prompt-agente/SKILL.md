---
name: revisar-prompt-agente
description: Revisa ou escreve o prompt de sistema (System Message) de um agente de IA na estrutura de oito seções, com instruções de ferramenta, restrições com alternativa e critérios de escalação. Use quando a pessoa pedir para melhorar, revisar ou criar o prompt de um agente, ou quando o agente se comporta de forma imprevisível.
---

# Prompt de agente

O prompt de tarefa precisa acertar uma resposta. O prompt de agente orienta dezenas de decisões seguidas, inclusive em situações que ninguém previu. Ele funciona como um contrato operacional.

## As oito seções

| # | Seção | Pergunta que responde |
|---|---|---|
| 1 | Identidade | Quem é o agente, em que contexto opera e qual a missão |
| 2 | Audiência e contexto | Quem fala com ele, por qual canal, com que expectativa |
| 3 | Capacidades e ferramentas | O que pode fazer e **quando** usar cada ferramenta |
| 4 | Comportamentos obrigatórios | O que sempre faz (coletar antes de agir, confirmar antes de ação irreversível, registrar) |
| 5 | Restrições e proibições | O que nunca faz (fora de escopo, dados que não compartilha, ações que não executa) |
| 6 | Protocolos de casos especiais | Usuário insatisfeito, dados incompletos, pergunta fora do escopo, falha de ferramenta |
| 7 | Tom e formato | Formalidade, tamanho, listas ou parágrafos, emojis conforme o canal |
| 8 | Critérios de escalação | Quando e como passar para uma pessoa e o que dizer ao usuário |

## Técnicas que ajudam

- **Instrução de ferramenta concreta.** Troque "use as ferramentas disponíveis" por "antes de responder sobre pedidos, consulte `buscar_pedidos_por_cpf_do_cliente`".
- **Pensar antes de chamar a ferramenta.** Peça que o agente articule internamente qual informação precisa e por quê.
- **Exemplos (few-shot)** para casos extremos e comportamentos próprios do domínio.
- **Proibição com alternativa.** Em vez de "não invente preços", escreva "quando não souber o preço exato, diga que vai verificar e consulte `buscar_catalogo_produto`".
- **Verificação de progresso** em tarefas longas: depois de cada grupo de ações, conferir se o objetivo do usuário está sendo atendido.
- **Template dinâmico** quando o mesmo agente atende vários clientes: um template único, com a configuração de cada cliente no banco, carregada pelo identificador no início da conversa.

## Sinais de problema

- Mais de 2.000 palavras: veja o que ficaria melhor nas ferramentas ou no fluxo. Prompt longo e prescritivo demais costuma piorar o comportamento.
- Mais de 3.000 a 4.000 palavras e ainda com casos importantes descobertos: é um dos sinais para dividir em agentes (skill `single-ou-multiagente`).
- Regras que precisam acontecer sempre (validar CPF, registrar log, pedir confirmação antes de cancelar) escritas só no prompt. Elas pertencem ao workflow, que é determinístico.
- Instruções contraditórias entre seções.

## Como revisar

1. Mapeie o prompt atual nas oito seções e marque o que falta ou está vago.
2. Liste o que deveria sair do prompt e ir para o fluxo ou para a ferramenta.
3. Proponha o prompt revisado, completo, pronto para colar.
4. Sugira de 20 a 30 casos de teste (comuns e extremos), com a resposta correta de cada um, e lembre o roteiro de iteração: uma mudança por vez, rodando todos os casos depois de cada mudança, com o prompt versionado no Git.

## No livro

Capítulo 5 (estrutura, técnicas, templates dinâmicos e iteração). Fronteira entre workflow e agente: seção 9.1. Templates prontos: Apêndice A (A.1, A.2 e A.5).

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
