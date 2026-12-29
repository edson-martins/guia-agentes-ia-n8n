---
name: lgpd-agente
description: Revisa um agente de IA do ponto de vista técnico da LGPD, cobrindo mapeamento de dados pessoais, o que vai para a API do modelo, anonimização, retenção automática, consentimento no canal conversacional e direitos do titular. Use quando o agente tratar dados de clientes no Brasil, ao enviar dados pessoais para um LLM de terceiro, ou ao montar a política de retenção. Não substitui orientação jurídica.
---

# LGPD em agentes de IA

Esta skill trata da LGPD do ponto de vista técnico e de arquitetura. Ela **não substitui orientação jurídica**. Para decisões de conformidade, a pessoa deve consultar o encarregado de dados (DPO) ou a assessoria jurídica. Diga isso na resposta.

A conta de um vazamento chega pela ANPD e também pelo Reclame Aqui, pelo print nas redes e pela imprensa. Conformidade aqui é questão de sobrevivência do produto.

## O que pesa no design

| Obrigação | No agente |
|---|---|
| Base legal (art. 7º) | Para atendimento, as mais comuns são consentimento, execução de contrato e legítimo interesse. Defina qual vale para cada finalidade |
| Transparência (arts. 6º, VI e 9º, II) | O usuário sabe que fala com um sistema automatizado. Decisão automatizada que o afeta pode ser revista (art. 20) |
| Minimização (art. 6º, III) | Colete só o necessário para a finalidade. Agente de agendamento não precisa de histórico médico; dados de saúde são sensíveis (art. 11) |
| Finalidade (art. 6º, I) | Dado coletado para uma finalidade não é usado depois para outra incompatível |
| Retenção limitada | Eliminar quando a finalidade acabar |
| Direitos do titular (art. 18) | Acesso, correção, eliminação, portabilidade e revogação do consentimento têm um caminho no sistema |

## O que vai para a API do modelo

Enviar dados pessoais a um LLM de terceiro é compartilhar com um operador e, como o processamento costuma ser fora do Brasil, é transferência internacional (arts. 33 a 36; Resolução CD/ANPD nº 19/2024, com cláusulas-padrão). Antes de enviar, confirme:

- O contrato com o fornecedor tem DPA adequado?
- Em que região os dados são processados?
- O fornecedor permite que os dados não sejam usados para treinar modelos?

Para dados de saúde e financeiros, considere modelos auto-hospedados.

## Implementações no fluxo

- **Anonimização antes do LLM**, quando a identidade não importa para a análise: trocar nome, CPF, telefone e e-mail por marcadores, nos campos e no texto livre. Se o fluxo guarda a correspondência para devolver o nome depois, isso é pseudonimização (art. 13, § 4º) e o dado continua pessoal.
- **Filtro de PII na saída** (skill `guardrails`).
- **Retenção automática**: workflow diário que anonimiza ou exclui o que passou do prazo, em lotes, e grava cada lote numa tabela de auditoria que só aceita inserção.
- **Consentimento no canal**, quando ele for a base legal: apresentação que diz que é automatizado, o que é coletado e para quê, um jeito claro de recusar e o registro do aceite ou da recusa com data, hora e versão da política.
- **Logs e cache sem dado pessoal** de outro cliente; dados de cartão nunca em log nem em cache (PCI DSS).

## Como revisar

1. Monte o mapa de dados:

| Dado | Origem (conversa, CRM, ERP) | Vai para o LLM? | Onde fica | Por quanto tempo | Base legal | Precisa? |
|---|---|---|---|---|---|---|

2. Aponte o que pode sair (minimização) e o que precisa ser anonimizado antes do LLM.
3. Verifique as implementações acima no fluxo (há workflow de retenção? auditoria só de inserção? registro de consentimento?).
4. Liste as perguntas para o DPO ou jurídico, como base legal escolhida, prazos de retenção e cláusulas com o fornecedor do modelo.

As multas da ANPD podem chegar a 2% do faturamento no Brasil, limitadas a R$ 50 milhões por infração (art. 52, II). Privacidade desde o projeto custa uma fração do que custa corrigir depois.

## No livro

Capítulo 12 (obrigações, mapeamento, anonimização e retenção no n8n, consentimento). Cache e PCI DSS: seção 16.4.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
