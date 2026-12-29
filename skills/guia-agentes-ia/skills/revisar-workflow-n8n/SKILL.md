---
name: revisar-workflow-n8n
description: Revisa workflows do n8n exportados em JSON contra as práticas de produção do livro, como workflow de erro, timeout, retry, SQL com parâmetros, segredos, autenticação de webhook, deduplicação, guardrail antes do agente, memória, ferramentas e registro de uso. Use quando a pessoa enviar ou apontar um .json do n8n, pedir revisão de um fluxo ou perguntar se ele está pronto para produção.
---

# Revisão de workflow n8n

Um script lê o JSON exportado e aplica regras objetivas. Depois, você completa com o que pede leitura humana. O script só usa Python 3 e não altera nenhum arquivo.

## 1. Rode o revisor

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" caminho/workflow.json
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" pasta/com/workflows/
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" pasta/ --json
```

Para exportar do n8n: abra o workflow, menu ⋯ → Download. O arquivo não leva as credenciais, só a referência a elas.

## 2. O que o script verifica

| Regra | Severidade | Capítulo |
|---|---|---|
| Webhook sem autenticação nem validação de assinatura | Alta | 9.4 |
| SQL montado com expressão (`{{ }}`) dentro da query, em vez de `$1, $2` e Query Parameters | Alta quando o valor vem de fora; Média quando é interno | 9.3 |
| Segredo escrito no nó (chave de API, token, header com valor fixo) | Alta | 9.4 |
| Memória simples do n8n no agente | Alta | 9.3 |
| Sem workflow de erro (Error Workflow) | Média | 10.4 |
| HTTP Request sem timeout | Média | 14.1 e 14.2 |
| Webhook de mensagens sem deduplicação pelo ID do evento | Média | 8.5 |
| Mensagem chega ao agente sem validação antes | Média | 11.2 e 11.3 |
| Ferramenta sem descrição clara para o modelo | Média | 4.3 |
| Max Iterations acima de 15 (ou não definido, Baixa) | Média | 9.3 |
| Agente sem System Message | Média | 5.2 |
| Mais de 15 ferramentas no mesmo agente | Média | 4.4 e 6.5 |
| Envio agendado para contatos sem marcar o que foi enviado | Média | 10.3 |
| Sem timeout de execução no workflow | Baixa | 6.2 |
| Prompt sem critério de escalação; fluxo sem caminho para uma pessoa | Baixa | 5.2 e 13 |
| Nada registra tokens, iterações e resultado do agente | Baixa | 9.3 e 15.1 |
| Retry do nó somado ao error handler; erro engolido sem tratamento | Baixa | 14.2 e 14.4 |
| Envio em lote sem pausa | Baixa | 10.3 |
| Webhook com caminho dinâmico (`/:id`), que muda a URL | Baixa | 9.4 |
| Ferramenta que muda estado em outro sistema | Para conferir | 4.5, 11.3 e 11.4 |
| AI Agent 1.x (removido no n8n 3.0) | Para conferir | Apêndice B |

As regras são heurísticas. Antes de reportar, abra o nó apontado e confirme. Se o contexto justificar a escolha (um webhook interno atrás de uma rede privada, por exemplo), diga isso em vez de repetir o achado.

## 3. O que pede leitura humana

Leia o workflow e responda também:

- **Fronteira de autonomia.** O que precisa acontecer sempre (validar CPF, registrar log, confirmar antes de cancelar) está no fluxo, e não só no prompt?
- **Ações de alto risco.** Há portão duplo ou aprovação antes de cobrar, cancelar, reembolsar ou excluir?
- **Dados pessoais.** O que vai para a API do modelo? Precisa ir? (skill `lgpd-agente`)
- **Degradação.** Se a ferramenta X cair, o usuário recebe resposta?
- **Idempotência das ações.** Repetir a execução duplica cobrança, registro ou mensagem?

## 4. Como entregar

1. Resumo em uma linha: quantos pontos altos, médios e baixos.
2. Os pontos de severidade alta primeiro, cada um com o nó, o risco em linguagem simples e a correção concreta (o trecho do nó corrigido, quando der).
3. Os médios agrupados por tema (erro e resiliência, segurança, agente).
4. Os pontos de leitura humana.
5. Para a visão completa de prontidão, ofereça o `teste-6-meses`.

Quando a correção for no SQL, mostre a query com `$1, $2…` e a lista de Query Parameters na ordem certa.

## No livro

Capítulos 9 (configuração do AI Agent, credenciais, testes), 10 (FAQ, handoff, proativo, tratamento de erros), 14 (resiliência) e 8.5 (idempotência). Workflows de referência no repositório do livro: https://github.com/edson-martins/guia-agentes-ia-n8n

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
