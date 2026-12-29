# Guia Enterprise de Boas Práticas para Agentes de IA · skills para Claude Code

As práticas do livro *Guia Enterprise de Boas Práticas para Agentes de IA*, de Edson Martins, em forma de skills e de um subagente para o Claude Code. Você abre o Claude Code na pasta do seu projeto e pede, por exemplo, "aplique o Teste dos 6 Meses no meu agente" ou "revise este workflow do n8n". Cada ponto da resposta traz o capítulo do livro onde o assunto é tratado.

Livro: https://go.hotmart.com/L107459109B · Workflows do livro: https://github.com/edson-martins/guia-agentes-ia-n8n

## Como instalar

No Claude Code, versão 2.1.275 ou mais nova, um comando só:

```
/plugin install guia-agentes-ia --marketplace edson-martins/guia-agentes-ia-n8n
```

Em versões anteriores, adicione o marketplace e depois instale:

```
/plugin marketplace add edson-martins/guia-agentes-ia-n8n
/plugin install guia-agentes-ia@edson-martins
```

Para receber atualizações, rode `/plugin marketplace update edson-martins`.

Também dá para testar sem instalar, a partir de uma cópia do repositório:

```bash
git clone https://github.com/edson-martins/guia-agentes-ia-n8n.git
claude --plugin-dir guia-agentes-ia-n8n/skills/guia-agentes-ia
```

## Como usar

Abra o Claude Code na pasta do seu projeto. As skills entram sozinhas quando o assunto aparece, e também podem ser chamadas pelo nome, como `/teste-6-meses` ou `/revisar-workflow-n8n`.

O revisor de workflows também roda sem o Claude Code, só com Python 3:

```bash
python3 skills/revisar-workflow-n8n/scripts/revisar_n8n.py pasta/com/workflows/
```

## O que vem no plugin

| Skill | Para quê | Capítulo |
|---|---|---|
| `teste-6-meses` | Diz se o agente tem chance real de continuar em produção daqui a seis meses | 1.6 |
| `decidir-agente` | Agente, pipeline com LLM, workflow ou script? | 3 |
| `contrato-ferramenta` | Nome, descrição, parâmetros, resposta e risco de cada ferramenta | 4 |
| `revisar-prompt-agente` | Prompt de sistema nas oito seções | 5 |
| `single-ou-multiagente` | Quando dividir em vários agentes e com qual padrão | 6.5 e 7 |
| `revisar-workflow-n8n` | Revisão automática do JSON do n8n mais a leitura humana | 9, 10 e 14 |
| `guardrails` | Cinco camadas de proteção e ferramentas de alto risco | 11 |
| `lgpd-agente` | Mapa de dados, o que vai para o LLM, anonimização, retenção, consentimento | 12 |
| `human-in-the-loop` | Supervisão, gatilhos de escalação e handoff | 13 |
| `resiliencia` | Retry com backoff, circuit breaker, degradação, idempotência | 14 |
| `observabilidade-evals` | Logs, métricas, traces, evals e gate de qualidade | 15 |
| `escalar-producao` | Queue mode, processamento assíncrono e cache | 16 |
| `custo-roi` | Custo do agente, otimizações e ROI em três cenários | 17 |

Subagente `revisor-producao`: roda o revisor de workflows, aplica o Teste dos 6 Meses e entrega um relatório único com o plano das três primeiras ações.

## O que o revisor de workflows verifica

Webhook sem autenticação, SQL montado com expressão em vez de parâmetros, segredo escrito no nó, memória de teste no agente, falta de workflow de erro, HTTP sem timeout, webhook de mensagens sem deduplicação, agente sem validação de entrada, ferramenta sem descrição, Max Iterations, System Message sem critério de escalação, envio agendado sem marcar o que foi enviado, falta de registro de tokens e iterações, entre outros. A lista completa, com severidade e capítulo, está em `skills/revisar-workflow-n8n/SKILL.md`.

As regras são heurísticas: cada achado é um ponto a conferir, e o contexto do projeto pode justificar a escolha.

## Avisos

- A skill de LGPD trata do lado técnico e não substitui orientação jurídica. Decisões de conformidade passam pelo encarregado de dados (DPO) ou pela assessoria jurídica.
- Os workflows do livro são templates de estudo, não soluções prontas para produção.
- As skills resumem as regras de decisão de cada capítulo. O raciocínio completo, os casos e os templates estão no livro.

## Testes

```bash
python3 tests/test_revisar_n8n.py
```
