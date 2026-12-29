---
name: contrato-ferramenta
description: Projeta ou revisa as ferramentas (tools) de um agente de IA, como nome, descrição, parâmetros, resposta e nível de risco. Use ao criar uma ferramenta nova, quando o agente escolhe a ferramenta errada, quando o conjunto de ferramentas cresce, ou ao revisar tools de um AI Agent do n8n.
---

# Contrato de ferramenta

A definição da ferramenta é um contrato entre o LLM e o seu código. O modelo decide a partir dele, e qualquer ambiguidade leva à ferramenta errada ou a nenhuma.

## As quatro partes do contrato

| Parte | Diz ao modelo | Exemplo bom |
|---|---|---|
| Nome | quando usar | `buscar_pedidos_por_cpf_do_cliente` (e não `buscar_dados`) |
| Descrição | para que serve, o que retorna, pré-requisitos e **quando não usar** | "Verifica se o prestador está livre no horário pedido e, se não estiver, retorna os próximos horários livres no mesmo dia" |
| Parâmetros | o que enviar, com tipo, formato e valores possíveis | `data: string (YYYY-MM-DD)` |
| Resposta | o que esperar de volta, sempre no mesmo formato | `{ disponivel: boolean, proximos_horarios: [] }` |

No n8n, o texto que o modelo lê é o nome e a descrição configurados no nó de ferramenta do lado do agente (Call n8n Workflow Tool, HTTP Request Tool). As descrições dentro dos nós do sub-workflow servem só para quem mantém.

## Cinco princípios

1. **Responsabilidade única.** Uma ferramenta faz uma coisa. Ferramenta "canivete suíço" confunde o modelo.
2. **Nome autoexplicativo.** Um engenheiro e o modelo entendem a função sem ler documentação.
3. **Descrição funcional precisa.** Inclua o que retorna, pré-requisitos e quando não usar.
4. **Parâmetros tipados e validados.** Tipos, valores possíveis e restrições.
5. **Resposta padronizada.** Cada variação de formato aumenta a taxa de erro. Quando fizer sentido, devolva a alternativa junto (os próximos horários livres, e não só "ocupado"), para poupar uma segunda chamada.

## Risco de cada ferramenta

| Categoria | Exemplos | O que exigir |
|---|---|---|
| Leitura (baixo) | consultar pedido, agenda, catálogo | Prefira sempre que possível; cuide de desempenho com cache e paginação |
| Criação (médio) | criar registro, enviar mensagem | Validação de parâmetros antes da ação |
| Ação de alto risco | cobrar, cancelar, reembolsar, excluir | Portão duplo (o LLM decide e uma validação independente confirma parâmetros e autorização), confirmação explícita ou aprovação assíncrona, log imutável |

Quando várias ferramentas de ação dividem as mesmas regras (valor máximo, horário permitido, registro duplicado, regras do domínio), crie um sub-workflow de validação reutilizável por onde toda ação passa.

## O conjunto de ferramentas

- O problema costuma ser a sobreposição de sentido entre ferramentas, mais do que a quantidade.
- Meça quantas vezes cada uma é chamada. As que quase nunca aparecem podem sair ou ser fundidas; as chamadas para situações muito diferentes talvez precisem ser divididas.
- Acima de 15 a 20 ferramentas, considere agentes especializados por domínio.
- Cada ferramenta tem versão registrada e testes de sucesso, falha e casos extremos. Quando a API por trás muda, a ferramenta é atualizada e o agente reavaliado.

## Como revisar

Para cada ferramenta, preencha:

| Ferramenta | Nome diz quando usar? | Descrição tem "quando não usar"? | Parâmetros tipados? | Resposta fixa? | Risco | Proteção exigida | Ajuste sugerido |
|---|---|---|---|---|---|---|---|

Se houver workflows do n8n, o revisor automático aponta ferramentas sem descrição e ferramentas de ação:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/revisar-workflow-n8n/scripts/revisar_n8n.py" caminho/do/workflow.json
```

Ao propor uma descrição nova, escreva o texto pronto para colar no nó.

## No livro

Capítulo 4, seções 4.3 a 4.5 (contrato, princípios, conjunto e categorias). Risco e portão duplo: seções 11.3 e 11.4.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
