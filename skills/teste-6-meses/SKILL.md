---
name: teste-6-meses
description: Aplica o Teste dos 6 Meses a um agente de IA (ou ao projeto de um) e diz se ele tem chance real de continuar em produção daqui a seis meses. Use quando a pessoa pedir para avaliar, revisar ou validar um agente, perguntar se ele está pronto para produção, ou mencionar o "Teste dos 6 Meses".
---

# Teste dos 6 Meses

O agente que entrega valor e o agente que é desligado em silêncio seis meses depois costumam se diferenciar em três pontos. Se o agente passa nos três, ele tem chance real de continuar em produção. Se falha em algum, a contagem regressiva já começou, mesmo que ninguém tenha percebido.

## Os três critérios

1. **Simplicidade deliberada.** Comece com o design mais simples que atende ao caso de uso. Agentes extras, ferramentas extras e camadas de orquestração só entram quando a simplicidade mostrou o limite.
2. **Resiliência desde o design.** Todo design antecipa falha de ferramenta, resposta inesperada do LLM e entrada malformada. Resiliência pensada depois de ir para produção já chega tarde.
3. **Governança desde a primeira linha.** Segurança, privacidade e supervisão humana fazem parte do primeiro desenho. No Brasil, isso inclui a LGPD por padrão.

## Como aplicar

Primeiro, junte o que existe: workflows exportados do n8n (`.json`), prompts, descrição do caso de uso, lista de ferramentas, como a equipe monitora. Pergunte o que faltar, em poucas perguntas.

Depois, avalie cada critério com as perguntas abaixo. Use as outras skills deste plugin para aprofundar onde houver dúvida.

**1. Simplicidade deliberada**
- O caso de uso precisa mesmo de um agente? (skill `decidir-agente`)
- Se há vários agentes, os sinais de limite do agente único aparecem? (skill `single-ou-multiagente`)
- Cada ferramenta tem uma responsabilidade e um contrato claro? (skill `contrato-ferramenta`)
- O prompt tem menos de 2.000 palavras e não tenta resolver no texto o que caberia no fluxo? (skill `revisar-prompt-agente`)

**2. Resiliência desde o design**
- Existe workflow de erro, retry com backoff só para erros temporários, timeout, fallback e idempotência? (skills `resiliencia` e `revisar-workflow-n8n`)
- O que acontece com o usuário quando cada dependência cai? Alguém já derrubou cada uma de propósito num ambiente de teste?
- Os modos de degradação estão documentados?

**3. Governança desde a primeira linha**
- Há guardrails em camadas antes e depois do LLM? (skill `guardrails`)
- Os dados pessoais estão mapeados, minimizados e com retenção definida? (skill `lgpd-agente`)
- Está claro quando uma pessoa aprova, assume ou revisa? (skill `human-in-the-loop`)
- Alguém mede qualidade, custo e incidentes toda semana? (skills `observabilidade-evals` e `custo-roi`)

Quando houver workflows do n8n, rode o revisor automático antes de concluir:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" caminho/dos/workflows
```

## Resposta

Entregue nesta ordem:

1. **Veredito** em uma linha: passa nos três, ou em qual critério a contagem regressiva começou.
2. **Tabela** com os três critérios: situação (passa, atenção, falha), a evidência que você viu (nó, arquivo, trecho do prompt) e o que fazer.
3. **Três primeiras ações**, em ordem de risco, cada uma com o capítulo do livro.
4. **O que ficou sem evidência**, para a pessoa confirmar (por exemplo, quem monitora o agente).

Não marque um critério como aprovado sem ter visto a evidência. Se a pessoa não mostrou algo, diga que ficou sem verificar.

## No livro

Capítulo 1, seção 1.6 (os três princípios). O teste volta nos capítulos 7.5 (simplicidade), 14 (resiliência), 11 a 13 (governança) e 17.3 (a conta do sexto mês).

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
