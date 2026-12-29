# Biblioteca de Workflows — Guia Enterprise de Boas Práticas para Agentes de IA

Workflows referenciados no Apêndice B do livro. Todos usam nodes nativos
do n8n (HTTP Request, Postgres, Redis) e os nodes de IA do pacote
`@n8n/n8n-nodes-langchain` (AI Agent, Chat Model, Memory, Tools) para os
fluxos que envolvem raciocínio do agente — consistente com o que o
Capítulo 9.3 ensina.

**Este é um ambiente de estudo isolado, independente de qualquer sistema
em produção.** As tabelas (`business`, `faq`, `appointments`, etc.) e a
API de apoio (`ambiente-estudo-api.json`) foram criadas só pra você
conseguir rodar os exemplos do livro do zero, com dados de teste — não
representam o schema de nenhum produto real. **Comece pelo
`GUIA_AMBIENTE_ESTUDO.md`**, que tem o passo a passo completo de setup
antes de importar qualquer workflow.

**Estes são templates de partida, não soluções plug-and-play** (mesmo
aviso do Apêndice B): revise credenciais, URLs de webhook e prompts de
sistema antes de qualquer uso em produção.

## Versão do n8n

Esta versão dos workflows foi testada no n8n 2.49.9, com Postgres e Redis. A versão anterior foi testada no n8n 1.123.82, a mesma citada na Nota legal do livro, e os recursos usados nas correções (Query Parameters em array, autenticação por header no Webhook, timeout no HTTP Request) existem também na 1.x. No n8n 2.x, três cuidados antes de testar:

- **Variáveis de ambiente.** A versão 2 bloqueia por padrão o acesso a `$env`. Defina `N8N_BLOCK_ENV_ACCESS_IN_NODE=false` no ambiente da instância (veja o passo 4 do `GUIA_AMBIENTE_ESTUDO.md`).
- **Publicação.** Na versão 2, salvar e publicar são etapas separadas. Depois de importar, use **Publish** para o workflow receber chamadas de produção.
- **Workflow de erro.** Na versão 2, o `error-handler-backoff.json` também precisa estar publicado. Sem isso, o n8n registra no log que o workflow de erro "is not active" e não o executa.

Os nós **HTTP Request Tool** (legado) e as versões 1.x do **AI Agent** usados aqui funcionam na 2.x, mas foram removidos no n8n 3.0. Uma versão destes arquivos para a 3.x será publicada neste repositório.

## Diferenças em relação aos fluxos do livro

Os fluxos em YAML dos capítulos são didáticos. Estes arquivos são implementações de partida e, em alguns detalhes, fazem escolhas diferentes:

- `handoff-humano-redis.json`: TTL do modo humano de 1 hora (no livro, 30 minutos).
- `lembrete-agendamento.json`: verificação a cada 30 minutos (no livro, a cada hora).
- `faq-dinamico-sheets.json`: o FAQ sincronizado fica no Postgres (no livro, em cache no Redis).
- `avaliacao-pipeline.json`: avaliação diária às 6h (no livro, semanal).
- `error-handler-backoff.json`: até 3 novas tentativas por hora, com espera de 30 s, 60 s e 120 s mais um valor aleatório, e alerta ao operador pelo WhatsApp.

## O que mudou nesta versão

Os workflows passaram pelo revisor automático do plugin de skills do livro (`revisar-workflow-n8n`) e foram corrigidos. Na versão anterior, ele encontrava 23 pontos de severidade alta e 35 médios; nesta, nenhum dos dois. Continuam alguns pontos de severidade baixa que dependem do seu caso, como registrar tokens por execução e critérios de escalação nos prompts de qualificação e dos sub-agentes.

- **SQL com parâmetros.** As queries montavam o texto com `{{ }}` e valores vindos do webhook, do LLM ou da planilha. Um nome com apóstrofo quebrava a query, e um valor malicioso podia alterar o SQL. Agora toda query usa `$1, $2…` com os valores em **Options → Query Parameters**, numa expressão que devolve um array (`{{ [ $json.body.nome ?? null, … ] }}`). O `?? null` mantém cada valor na sua posição quando um campo não vem.
- **Webhooks autenticados.** Todos os webhooks usam **Authentication → Header Auth** e só aceitam chamadas com o header `X-Api-Key` correto. As ferramentas que chamam webhooks do próprio n8n enviam esse header, e o WAHA envia pelo `customHeaders` (veja o passo 7 do guia).
- **Workflow de erro.** Os workflows apontam para o `error-handler-backoff.json` em **Settings → Error Workflow**.
- **Timeout.** Toda chamada HTTP tem timeout (15 s para WAHA e Google, 60 s para baixar arquivo, 120 s para a API da Anthropic), e cada workflow tem um tempo máximo de execução.
- **Limite de iterações.** Cada AI Agent para em 10 iterações (Capítulo 9.3), para um loop de ferramentas não consumir tokens sem limite.
- **Deduplicação.** O WAHA reenvia o evento quando não recebe resposta a tempo. Os quatro fluxos de WhatsApp gravam o ID da mensagem na tabela `processed_events` e respondem sem processar quando o mesmo ID chega de novo.
- **Validação de entrada antes do agente.** Os fluxos de WhatsApp têm o nó `Validar Entrada (guardrail)`, a primeira camada do Capítulo 11. Mensagem vazia não segue. Mensagem com padrão de prompt injection não chega ao agente, fica registrada em `execution_logs` e recebe uma resposta neutra. Texto acima de 2.000 caracteres é cortado.
- **Lembrete marcado com o ID certo.** O `lembrete-agendamento.json` marcava o envio usando o ID da resposta do WAHA, e não o do agendamento. O lembrete não ficava marcado e podia ser enviado de novo na verificação seguinte.
- **Cancelamento só do próprio chat.** A rota `/appointments/cancel` cancelava qualquer agendamento pelo ID. Agora só cancela agendamentos do `chat_id` que pediu.
- **`/business-info` com o id na query.** O caminho dinâmico `business-info/:business_id` faz o n8n colocar o ID do webhook na frente da URL, e a chamada documentada não chegava ao workflow. Agora a rota é `GET /business-info?business_id=1`.
- **FAQ sem resultado.** Quando a busca não encontrava nada, o webhook respondia vazio. Agora responde `{"resultados": []}`.
- **URLs estáveis.** Cada webhook tem um `webhookId` fixo, e a URL é a mesma importando pela interface ou pela linha de comando.

Se você já tinha importado a versão anterior, rode de novo o `schema-estudo.sql` (ele só cria o que falta, inclusive a nova tabela `processed_events`) e importe os workflows outra vez.

## Como importar

No painel do n8n: menu lateral → **Workflows** → **Import from File** →
selecione o `.json` correspondente.

Pela linha de comando, o n8n mantém o ID de cada workflow, e o vínculo com o workflow de erro já vem pronto:

```bash
n8n import:workflow --separate --input=pasta-com-os-json/
```

Importando pela interface, o n8n cria IDs novos. Nesse caso, abra cada workflow, vá em **Settings → Error Workflow** e escolha o `Guia Enterprise — 06. Error Handler com Backoff`.

## Tabela de referência

| Arquivo | Descrição | Capítulo | Nível |
|---|---|---|---|
| `ambiente-estudo-api.json` | API de apoio (companion) — endpoints de estudo backed por Postgres | — | Setup |
| `atendimento-smb-base.json` | Agente de atendimento base com WhatsApp + Claude | Cap. 9 | Iniciante |
| `qualificacao-leads.json` | Qualificação de leads com 5 campos e CRM | Cap. 9 | Iniciante |
| `faq-dinamico-sheets.json` | FAQ com sync Google Sheets (15 min) | Cap. 10 | Intermediário |
| `handoff-humano-redis.json` | Handoff com TTL auto-return e comando `!encerrar` | Cap. 10 | Intermediário |
| `multi-agent-manager.json` | Padrão Manager + Workers especializados | Cap. 7 | Avançado |
| `sub-agente-triagem-exemplo.json` | Sub-agente de triagem (bônus, não listado no livro) | Cap. 7 | Avançado |
| `sub-agente-faq-exemplo.json` | Sub-agente de FAQ (bônus, não listado no livro) | Cap. 7 | Avançado |
| `sub-agente-agendamento-exemplo.json` | Sub-agente de agendamento (bônus, não listado no livro) | Cap. 7 | Avançado |
| `sub-agente-suporte-exemplo.json` | Sub-agente de suporte técnico (bônus, não listado no livro) | Cap. 7 | Avançado |
| `error-handler-backoff.json` | Tratamento de erros com retry e alertas | Cap. 14 | Intermediário |
| `avaliacao-pipeline.json` | Pipeline de avaliação automatizada de qualidade | Cap. 15 | Avançado |
| `lembrete-agendamento.json` | Agente de lembretes com Google Calendar | Cap. 10 | Iniciante |
| `freebusy-cache.json` | Cache de disponibilidade de calendário com Redis | Cap. 10 | Intermediário |
| `documento-analise.json` | Extração estruturada de contratos e PDFs | Apênd. A | Avançado |

## Setup completo (schema, API de estudo, variáveis, ordem de importação)

Está tudo em **`GUIA_AMBIENTE_ESTUDO.md`** — schema SQL com dados de
exemplo (`schema-estudo.sql`), a API de apoio, a tabela completa de
variáveis de ambiente, credenciais necessárias, e a ordem correta de
importação e teste. Esta seção do README só resume o essencial; o guia
é a fonte de verdade.

## Credenciais a configurar no n8n

- **Anthropic** (nos nodes `Anthropic Chat Model`, tipo `@n8n/n8n-nodes-langchain.lmChatAnthropic`)
- **Postgres** (em todos os nodes Postgres) — aponte pro banco criado com `schema-estudo.sql`
- **Header Auth** (em todos os nodes Webhook) — nome `X-Api-Key`, valor igual ao da variável `API_INTERNAL_KEY`
- **Redis** (workflows 04 e 09)
- **Google Sheets OAuth2** (workflow 03, opcional)
- **Google Calendar OAuth2** (workflow 09, opcional)

## Sobre o padrão Multi-Agente (workflow 05)

O `multi-agent-manager.json` referencia 4 sub-workflows por ID
(`SUBSTITUA_PELO_ID_...`). Os 4 já estão nesta biblioteca prontos pra
importar (`sub-agente-triagem-exemplo.json`, `sub-agente-faq-exemplo.json`,
`sub-agente-agendamento-exemplo.json`, `sub-agente-suporte-exemplo.json`)
— só falta importar cada um, copiar o ID do workflow que o n8n gera, e
colar no campo `workflowId` do node `Tool` correspondente no Manager.

Dependências entre eles:
- **Sub-agente de FAQ** precisa do workflow 03 (`faq-dinamico-sheets.json`) importado e ativo — consome o webhook `/faq-consultar` dele.
- **Sub-agente de Agendamento** precisa do workflow 09 (`freebusy-cache.json`) importado e ativo, e de rotas `/appointments` e `/appointments/cancel` na sua API interna.
- **Sub-agente de Suporte Técnico** precisa do workflow 04 (`handoff-humano-redis.json`) importado e ativo — consome o webhook `/handoff-ativar` dele.
- **Sub-agente de Triagem** não tem dependência externa — só a chamada ao modelo.

Ordem recomendada de importação: 03, 04, 09 → depois os 4 sub-agentes →
depois o `multi-agent-manager.json` por último (é o único que referencia
os IDs dos outros).

## Dúvidas ou problemas com um fluxo específico

Descreva o comportamento esperado vs. observado e o node onde travou —
isso acelera muito o diagnóstico.
