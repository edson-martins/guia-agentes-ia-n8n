---
name: human-in-the-loop
description: Define onde uma pessoa aprova, supervisiona ou assume a conversa de um agente de IA, incluindo HITL ou HOTL, gatilhos de escalação, handoff que não frustra o usuário e o ciclo semanal de melhoria a partir dos casos escalados. Use ao desenhar a supervisão humana, o handoff para atendente ou os critérios para dar mais autonomia ao agente.
---

# Supervisão humana

Quanta autonomia o agente tem depende da confiança conquistada com dados reais, e essa calibração não termina.

## HITL ou HOTL

| Modelo | Como funciona | Quando |
|---|---|---|
| Human-in-the-Loop (HITL) | A pessoa aprova, informa ou redireciona antes da ação | Início do deploy e ações de alto risco |
| Human-on-the-Loop (HOTL) | O agente age sozinho; a pessoa monitora e intervém quando ele alerta | Depois de taxa de acerto validada |

O agente começa em HITL, passa para HOTL conforme os acertos se confirmam e pode manter zonas de HITL permanentes para ações de alto risco. Os times erram nas duas pontas: liberam autonomia cedo demais, ou nunca saem do HITL e a aprovação vira gargalo. **Defina antes o critério de transição**, como uma taxa mínima de acerto num volume mínimo de casos.

## Gatilhos de escalação

Defina com antecedência e de forma objetiva:

- Número máximo de tentativas sem avanço.
- Sentimento negativo intenso.
- Pedido de ação irreversível de alto valor (cancelar contrato, reembolso acima do limite, excluir dados): sempre com aprovação humana.
- Pedido explícito do usuário: atendido na hora, sem desvio nem pergunta extra.
- Emergência, em contextos de saúde e segurança: protocolo imediato. Num agente de clínica, por exemplo, orientar a ligar para o SAMU (192) antes de qualquer outra coisa.

## Handoff que não frustra

1. Reconhecer logo que a situação pede uma pessoa e dizer com clareza que vai transferir, sem mais uma tentativa que falha.
2. Informar quanto tempo vai esperar. Sem atendente disponível, oferecer um horário de retorno.
3. Entregar a quem assume o histórico, o que o agente tentou e por que não funcionou. Se o usuário repetir o problema, o handoff falhou.
4. Devolver o controle ao agente de forma explícita (no livro, o atendente digita `!encerrar`), com um TTL como rede de segurança para o usuário nunca ficar preso no modo humano. O TTL é renovado a cada mensagem da sessão.

Métricas: taxa de handoff por categoria, espera depois do handoff, resolução no handoff e satisfação das conversas com handoff.

## Ciclo de melhoria

O maior valor da supervisão está no aprendizado. Toda semana:

- revisar todos os handoffs e uma amostra de 20 a 30 conversas resolvidas pelo agente;
- classificar a causa raiz (instrução insuficiente, ferramenta ausente, caso fora do escopo);
- a causa que se repete vira prioridade na próxima mudança de prompt ou ferramenta.

## Como responder

1. Tabela de ações do agente com o nível de supervisão de cada uma (HITL permanente, HITL até validar, HOTL) e o critério de transição.
2. Lista de gatilhos de escalação para o caso, com o limite concreto de cada um.
3. Desenho do handoff: mensagem ao usuário, aviso à equipe com contexto, volta ao agente e TTL.
4. O ritual semanal com quem faz e onde ficam os casos.

## No livro

Capítulo 13 (modelos, gatilhos, handoff, ciclo de melhoria). Implementação do handoff com Redis e `!encerrar`: seção 10.2 e workflow `handoff-humano-redis.json`.

*Guia Enterprise de Boas Práticas para Agentes de IA*, Edson Martins: https://go.hotmart.com/L107459109B
