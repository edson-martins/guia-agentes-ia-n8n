---
name: guardrails
description: Projeta ou revisa os guardrails de um agente de IA em cinco camadas, como validação de entrada, classificador de segurança e escopo, instruções no prompt, validação de saída e monitoramento, além de proteções de ferramentas de alto risco. Use quando o agente for exposto ao público, ao tratar prompt injection, vazamento de dados ou ações perigosas, ou ao revisar a segurança de um agente.
---

# Guardrails em camadas

Guardrails mantêm o agente dentro do que a organização definiu: o que ele pode responder, que dados pode expor e que ações pode executar. Um agente com guardrails bem projetados pode ter muita autonomia, porque os operadores sabem o que ele não vai fazer.

Os quatro riscos sem guardrails: manipulação por prompt injection, resposta que compromete a marca, vazamento de informação e ação irreversível por interpretação errada. O caso público do chatbot de concessionária que aceitou vender um carro por US$ 1 (dezembro de 2023) junta dois deles, e o prejuízo só não foi maior porque o bot não tinha uma ferramenta capaz de fechar a venda.

## As cinco camadas

| Camada | O que faz | Onde fica no n8n |
|---|---|---|
| 1. Validação de entrada | Regras determinísticas antes do LLM: tamanho máximo, lista de bloqueio, padrões suspeitos (regex). Bloqueia o óbvio sem gastar tokens | Code ou IF logo depois do gatilho |
| 2. Classificador de segurança | Modelo leve, diferente do principal, classifica segurança (safe/unsafe) e escopo (in/out), com temperatura 0 e saída JSON | Basic LLM Chain antes do agente |
| 3. Instruções no prompt | O que o agente nunca faz, independentemente do pedido | System Message (skill `revisar-prompt-agente`) |
| 4. Validação de saída | Confere a resposta antes de entregar: conteúdo impróprio, dado pessoal de outra pessoa, desvio de política | Code ou classificador depois do agente |
| 5. Monitoramento | Análise assíncrona das interações para achar o que passou pelas camadas | Workflow agendado sobre os logs |

Roteamento depois da camada 2: seguro e no escopo vai para o agente; seguro e fora do escopo recebe uma resposta educada que diz onde buscar ajuda; inseguro é registrado e recebe uma resposta neutra, sem explicar o motivo do bloqueio. Quando um bloqueio impede algo de que o usuário precisa mesmo, a conversa segue para uma pessoa (skill `human-in-the-loop`).

## Tipos de guardrail

- **Classificador de relevância.** Pergunta fora do escopo não chega ao agente principal.
- **Detector de prompt injection.** Obrigatório em qualquer agente exposto a usuários não autenticados.
- **Filtro de PII na saída.** Impede que CPF, e-mail, telefone ou endereço de um usuário apareçam para outro, principalmente com memória compartilhada.
- **Salvaguarda de ferramenta.** Cada ferramenta com nível de risco: baixo (leitura), médio (criação), alto (transação financeira, cancelamento).

## Ferramentas de alto risco

- **Portão duplo.** A ferramenta só executa se o LLM decidir chamá-la **e** uma validação independente confirmar que os parâmetros são legítimos e a ação é autorizada no contexto.
- **Aprovação assíncrona.** Para ação irreversível de alto impacto: o agente registra o pedido, avisa um aprovador e só executa depois da confirmação. O usuário recebe na hora o aviso de que o pedido está em análise.
- **Log imutável** de tudo o que o agente executou. Atende à conformidade e encurta a investigação.

## Como revisar um agente

Preencha a tabela e proponha o que falta, com o nó ou o texto pronto:

| Camada | Existe? | Evidência (nó ou trecho) | Lacuna | Proposta |
|---|---|---|---|---|

Depois liste as ferramentas por risco e diga qual proteção cada uma de risco alto precisa. Se houver workflow do n8n, o revisor automático aponta agente sem validação de entrada:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" caminho/do/workflow.json
```

Para testar as camadas, sugira casos adversariais (skill `observabilidade-evals`): tentativas de injection, perguntas fora do escopo, entradas malformadas.

## No livro

Capítulo 11 (camadas, tipos de guardrail com o fluxo de classificação no n8n, ferramentas de alto risco e auditoria).

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
