#!/usr/bin/env python3
"""Revisa workflows do n8n (JSON exportado) contra as práticas do
"Guia Enterprise de Boas Práticas para Agentes de IA" (Edson Martins).

Uso:
  python3 revisar_n8n.py arquivo.json [outro.json ...]   # um ou vários arquivos
  python3 revisar_n8n.py pasta/                          # todos os .json da pasta
  python3 revisar_n8n.py pasta/ --json                   # saída em JSON

Só usa a biblioteca padrão do Python 3. Não altera nenhum arquivo.
Cada achado traz a severidade, o nó, o que fazer e o capítulo do livro.
As regras são heurísticas: um achado é um ponto a conferir, e o contexto do
projeto pode justificar a escolha. Código de saída 1 quando há achado de severidade alta.
"""
import json
import os
import re
import sys

SEV = {'alta': 0, 'media': 1, 'baixa': 2, 'info': 3}
ROTULO = {'alta': 'Alta', 'media': 'Média', 'baixa': 'Baixa', 'info': 'Para conferir'}

AGENTE = '@n8n/n8n-nodes-langchain.agent'
MEMORIA_SIMPLES = ('memoryBufferWindow', 'memorySimple')
FERRAMENTAS = ('toolHttpRequest', 'toolWorkflow', 'toolCode', 'httpRequestTool', 'mcpClientTool')
ENVIO = re.compile(r'(sendText|sendMessage|/messages|whatsapp|telegram|sendTemplate|send_message|chat\.postMessage|smtp|sendEmail)', re.I)
SEGREDO_PADROES = [
    (re.compile(r'\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}'), 'chave de API (sk-…)'),
    (re.compile(r'\bAKIA[0-9A-Z]{16}\b'), 'chave de acesso AWS'),
    (re.compile(r'\bBearer\s+[A-Za-z0-9._~+/=-]{24,}'), 'token Bearer'),
    (re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}'), 'token do Slack'),
    (re.compile(r'\bgh[pousr]_[A-Za-z0-9]{30,}'), 'token do GitHub'),
    (re.compile(r'\bEAA[A-Za-z0-9]{40,}'), 'token da Meta'),
]
NOME_SEGREDO = re.compile(r'(api[-_ ]?key|apikey|token|secret|senha|password|authorization)', re.I)


def tipo_curto(t):
    return (t or '').split('.')[-1]


def texto(o):
    return json.dumps(o, ensure_ascii=False)


def eh_expressao(v):
    return isinstance(v, str) and (v.startswith('=') or '{{' in v or '$env' in v or '$credentials' in v)


class Revisao:
    def __init__(self, caminho, wf):
        self.caminho = caminho
        self.wf = wf
        self.nos = wf.get('nodes', []) or []
        self.por_nome = {n.get('name'): n for n in self.nos}
        self.achados = []
        self.saida = {}      # nome -> [destinos] (conexões main)
        self.entrada = {}
        self.sub = {}        # nó raiz -> nós ligados por ai_* (modelo, memória, ferramentas)
        for orig, tipos in (wf.get('connections') or {}).items():
            for tipo_con, listas in (tipos or {}).items():
                for lista in listas or []:
                    for c in lista or []:
                        dest = c.get('node')
                        if tipo_con == 'main':
                            self.saida.setdefault(orig, []).append(dest)
                            self.entrada.setdefault(dest, []).append(orig)
                        else:
                            self.sub.setdefault(dest, []).append((tipo_con, orig))
        self.texto_todo = texto(wf)

    def add(self, sev, regra, no, problema, fazer, cap):
        self.achados.append({'severidade': sev, 'regra': regra, 'no': no, 'problema': problema, 'fazer': fazer, 'capitulo': cap})

    def nos_tipo(self, *sufixos):
        return [n for n in self.nos if any(tipo_curto(n.get('type')) == s or (n.get('type') or '').endswith(s) for s in sufixos)]

    def antes_de(self, nome, limite=30):
        """nós que vêm antes de `nome` pelas conexões main"""
        vistos, fila = [], list(self.entrada.get(nome, []))
        while fila and len(vistos) < limite:
            x = fila.pop(0)
            if x in vistos:
                continue
            vistos.append(x)
            fila += self.entrada.get(x, [])
        return vistos

    def depois_de(self, nome, limite=40):
        vistos, fila = [], list(self.saida.get(nome, []))
        while fila and len(vistos) < limite:
            x = fila.pop(0)
            if x in vistos:
                continue
            vistos.append(x)
            fila += self.saida.get(x, [])
        return vistos

    # ------------------------------------------------------------------
    def rodar(self):
        n_ag = self.nos_tipo('agent')
        agentes = [n for n in n_ag if n.get('type') == AGENTE]
        gatilhos = [n for n in self.nos if 'trigger' in tipo_curto(n.get('type')).lower() or tipo_curto(n.get('type')) == 'webhook']
        e_handler = any(tipo_curto(n.get('type')) == 'errorTrigger' for n in self.nos)
        e_sub = any(tipo_curto(n.get('type')) == 'executeWorkflowTrigger' for n in self.nos)
        webhooks = self.nos_tipo('webhook')
        settings = self.wf.get('settings') or {}

        # --- workflow de erro (10.4)
        if not e_handler and not settings.get('errorWorkflow') and (webhooks or self.nos_tipo('scheduleTrigger') or (agentes and not e_sub)):
            self.add('media', 'workflow-de-erro', '(configurações do workflow)',
                     'Nenhum workflow de erro configurado. Uma falha termina a execução sem aviso para a equipe nem resposta para o usuário.',
                     'Em Workflow Settings → Error Workflow, aponte para um workflow que começa com Error Trigger, avisa a equipe e responde ao usuário.',
                     '10.4')
        if not settings.get('executionTimeout') and (agentes or webhooks) and not e_handler:
            self.add('baixa', 'timeout-do-workflow', '(configurações do workflow)',
                     'Sem tempo máximo de execução. Um loop ou uma API travada segura a execução sem limite.',
                     'Defina Timeout Workflow em Workflow Settings, com um valor que caiba na espera de quem chamou.',
                     '6.2')

        # --- webhooks: autenticação (9.4) e deduplicação (8.5)
        for w in webhooks:
            p = w.get('parameters') or {}
            aut = p.get('authentication') or 'none'
            depois = self.depois_de(w.get('name'), 6)
            valida = any(re.search(r'(hmac|assinatura|signature|x-hub|validar.?token|bearer|verify)', texto(self.por_nome.get(d, {})), re.I) for d in depois)
            if aut == 'none' and not valida and not e_sub:
                self.add('alta', 'webhook-sem-autenticacao', w.get('name'),
                         'Webhook exposto sem autenticação e sem validação de assinatura logo depois. Qualquer pessoa com a URL dispara o fluxo.',
                         'Ative a autenticação do webhook (header/Bearer) ou valide a assinatura HMAC no primeiro nó do workflow.',
                         '9.4')
            if ':' in str(p.get('path') or ''):
                self.add('baixa', 'webhook-caminho-dinamico', w.get('name'),
                         'Caminho com parâmetro (%s). O n8n coloca o ID do webhook na frente desse caminho, e uma URL montada só com o path não chega ao workflow.' % p.get('path'),
                         'Use um caminho fixo e passe o valor na query ou no corpo, ou monte a URL com o ID do webhook que aparece no nó.',
                         '9.4')
        recebe_msg =webhooks and (agentes or re.search(r'messages|chatId|from|wamid|payload', self.texto_todo))
        dedup = re.search(r'(\bNX\b|"nx"|ON CONFLICT|dedup|idempot|message_id|wamid|ja_processad|já processad)', self.texto_todo, re.I)
        if recebe_msg and agentes and not dedup:
            self.add('media', 'sem-deduplicacao', webhooks[0].get('name'),
                     'O webhook recebe mensagens e não há deduplicação pelo ID do evento. Se o provedor reenviar a mesma mensagem, o agente responde duas vezes.',
                     'Grave o ID da mensagem no Redis com SET NX e TTL de algumas horas (ou chave única no banco) e pare a execução quando já existir.',
                     '8.5')

        # --- agentes (9.3, 5, 11, 13)
        for a in agentes:
            p = a.get('parameters') or {}
            op = p.get('options') or {}
            nome = a.get('name')
            mi = op.get('maxIterations')
            if mi is None:
                self.add('baixa', 'max-iterations', nome,
                         'Max Iterations não foi definido (o padrão do n8n é 10).',
                         'Defina um valor explícito entre 5 e 15, pensando no maior número de ferramentas que uma resposta precisa.',
                         '9.3')
            elif isinstance(mi, (int, float)) and mi > 15:
                self.add('media', 'max-iterations', nome, 'Max Iterations = %s. Loops longos multiplicam custo e latência.' % mi,
                         'Use entre 5 e 15. Se o agente precisa de mais, o problema provavelmente está nas ferramentas ou no prompt.', '9.3')
            sm = op.get('systemMessage') or ''
            if not str(sm).strip():
                self.add('media', 'sem-system-message', nome, 'O agente não tem System Message.',
                         'Escreva o prompt com identidade, audiência, ferramentas, comportamentos obrigatórios, restrições, casos especiais, tom e critérios de escalação.',
                         '5.2')
            else:
                palavras = len(re.sub(r'\{\{.*?\}\}', ' ', str(sm)).split())
                if palavras > 2000:
                    self.add('baixa', 'prompt-longo', nome, 'System Message com cerca de %d palavras.' % palavras,
                             'Veja se parte das instruções não ficaria melhor nas ferramentas ou no fluxo.', '5.5')
                if not re.search(r'(human|humano|atendente|escal|transfer|handoff)', str(sm), re.I):
                    self.add('baixa', 'sem-criterio-escalacao', nome, 'O prompt não diz quando passar a conversa para uma pessoa.',
                             'Inclua os critérios de escalação: tentativas sem avanço, pedido explícito, ação irreversível, sentimento muito negativo, emergência.',
                             '5.2 e 13.2')
            subs = self.sub.get(nome, [])
            mems = [self.por_nome.get(o) for t, o in subs if t == 'ai_memory']
            for m in mems:
                if m and tipo_curto(m.get('type')) in MEMORIA_SIMPLES:
                    self.add('alta', 'memoria-de-teste', m.get('name'),
                             'Memória simples (guardada no próprio n8n). Serve para teste e se perde em reinício e em queue mode.',
                             'Em produção, use Postgres Chat Memory ou Redis Chat Memory com a sessão como chave.', '9.3')
            tools = [self.por_nome.get(o) for t, o in subs if t == 'ai_tool']
            tools = [t for t in tools if t]
            if len(tools) > 15:
                self.add('media', 'ferramentas-demais', nome, '%d ferramentas no mesmo agente.' % len(tools),
                         'Acima de 15 a 20 ferramentas, considere dividir em agentes especializados por domínio.', '4.4 e 6.5')
            for t in tools:
                self.ferramenta(t)
            # guardrail antes do agente (11.2 camada 1)
            antes = self.antes_de(nome)
            guard = [x for x in antes if re.search(r'(guard|valid|bloque|seguran|classific|tamanho|length|blocklist|escopo|scope|inject)', x + texto(self.por_nome.get(x, {}).get('parameters', {})), re.I)]
            if webhooks and not guard and not e_sub:
                self.add('media', 'sem-guardrail-de-entrada', nome,
                         'A mensagem chega ao agente sem validação antes (tamanho, lista de bloqueio, padrões suspeitos).',
                         'Coloque a camada 1 antes do LLM: validações determinísticas e, para agente público, um classificador leve de segurança e escopo.',
                         '11.2 e 11.3')
            # handoff (13)
            if webhooks and not re.search(r'(handoff|humano|atendente|escal|transfer)', self.texto_todo, re.I):
                self.add('baixa', 'sem-handoff', nome, 'Não há caminho para passar a conversa a uma pessoa.',
                         'Defina os gatilhos de escalação e um handoff que informe a espera e entregue o histórico a quem assume.', '13.2 e 13.3')
            # observabilidade (9.3, 15.1)
            depois = self.depois_de(nome, 10)
            loga = any(re.search(r'(insert|log|token|usage|iterac|custo|metric)', texto(self.por_nome.get(d, {}).get('parameters', {})), re.I) for d in depois)
            if not loga:
                self.add('baixa', 'sem-registro-de-uso', nome, 'Nada registra tokens, iterações ou o resultado do agente depois da resposta.',
                         'Grave por execução: tokens, iterações, ferramentas chamadas, latência e se houve handoff. Sem isso não há custo por interação nem métrica.',
                         '9.3 e 15.1')
            if a.get('typeVersion') is not None and float(a.get('typeVersion')) < 2:
                self.add('info', 'compatibilidade-n8n', nome, 'AI Agent na versão %s do nó.' % a.get('typeVersion'),
                         'As versões 1.x do AI Agent foram removidas no n8n 3.0. Planeje a troca antes de atualizar.', 'Apêndice B')

        # --- HTTP Request (14.2)
        for h in self.nos_tipo('httpRequest'):
            p = h.get('parameters') or {}
            op = p.get('options') or {}
            nome = h.get('name')
            if not op.get('timeout') and not (op.get('response') or {}).get('timeout'):
                self.add('media', 'http-sem-timeout', nome, 'Chamada HTTP sem timeout definido.',
                         'Defina o timeout em Options. Sem ele, uma API lenta segura a execução e o usuário fica sem resposta.', '14.1 e 14.2')
            if h.get('retryOnFail') and (e_handler or settings.get('errorWorkflow')):
                self.add('baixa', 'retry-duplicado', nome, 'Retry do próprio nó ligado num workflow que também tem tratamento de erro.',
                         'Deixe uma lógica só de retry (retryOnFail: false quando o error handler faz o backoff), para as tentativas não se somarem.', '14.2')
            if h.get('onError') == 'continueRegularOutput' and not self.saida.get(nome):
                self.add('baixa', 'erro-engolido', nome, 'O nó continua em caso de erro e nada trata a falha depois dele.',
                         'Se a falha é aceitável, registre-a (estado pending ou log). Uma degradação silenciosa é mais perigosa que uma falha clara.', '14.4 e 10.4')

        # --- Postgres com SQL montado na mão (injeção)
        for pg in self.nos_tipo('postgres'):
            p = pg.get('parameters') or {}
            q = p.get('query') or ''
            if p.get('operation') == 'executeQuery' and '{{' in q:
                trechos = re.findall(r'\{\{(.*?)\}\}', q)
                perig = [t for t in trechos if not re.search(r'\$now|\$today|toISO|DateTime|^\s*\$env\.', t)]
                if perig:
                    externo = [t for t in perig if re.search(r'(\.body\b|\.params\b|\.query\b|headers|Webhook|\.mensagem\b|\.message\b|\.texto\b|\.text\b|termo|Pergunta|Resposta|\.nome\b|patient_name|empresa|cargo|chat_id|session|\.output\b|avaliacao|dados_extraidos|justificativa)', t, re.I)]
                    lista = ', '.join(t.strip()[:40] for t in (externo or perig)[:3])
                    if externo:
                        self.add('alta', 'sql-com-expressao', pg.get('name'),
                                 'SQL montado com valor que vem de fora (%s). Um texto com aspas quebra a query e um texto malicioso vira código SQL.' % lista,
                                 'Use $1, $2… na query e passe os valores em Options → Query Parameters.', '9.3 (query_parameters dos exemplos) e 11.1')
                    else:
                        self.add('media', 'sql-com-expressao', pg.get('name'),
                                 'SQL montado com expressão do n8n (%s). O valor é interno, mas uma aspa no conteúdo já quebra a query.' % lista,
                                 'Use $1, $2… na query e passe os valores em Options → Query Parameters.', '9.3 (query_parameters dos exemplos)')

        # --- segredos no workflow (9.4)
        vistos = set()
        for n in self.nos:
            s = texto(n.get('parameters', {}))
            for rx, rot in SEGREDO_PADROES:
                if rx.search(s) and (n.get('name'), rot) not in vistos:
                    vistos.add((n.get('name'), rot))
                    self.add('alta', 'segredo-no-workflow', n.get('name'), 'Parece haver %s escrito no nó.' % rot,
                             'Tire do workflow: use credenciais do n8n ou variáveis de ambiente e troque a chave exposta.', '9.4')
            hp = ((n.get('parameters') or {}).get('headerParameters') or {}).get('parameters') or []
            for item in hp:
                if NOME_SEGREDO.search(str(item.get('name', ''))) and item.get('value') and not eh_expressao(item.get('value')) and len(str(item.get('value'))) >= 12:
                    self.add('alta', 'segredo-no-workflow', n.get('name'), 'O header "%s" tem um valor fixo no nó.' % item.get('name'),
                             'Use credenciais do n8n ou variável de ambiente no lugar do valor fixo.', '9.4')

        # --- proativo: envio agendado para contatos sem marcar o envio (10.3)
        envio_contato = [n for n in self.nos if ENVIO.search(texto(n.get('parameters', {}))) and self.destino_do_item(n)]
        if self.nos_tipo('scheduleTrigger') and envio_contato:
            marca = re.search(r'(UPDATE|ON CONFLICT|enviado|_sent|sent_at|lembrete_enviado)', self.texto_todo, re.I)
            if not marca:
                self.add('media', 'envio-sem-marcacao', self.nos_tipo('scheduleTrigger')[0].get('name'),
                         'Fluxo agendado que envia mensagens sem marcar o que já foi enviado.',
                         'Marque o registro como enviado logo depois do envio (e filtre por ele na busca) para o mesmo contato não receber duas vezes.', '10.3')
            if self.nos_tipo('splitInBatches') and not self.nos_tipo('wait') and envio_contato:
                self.add('baixa', 'envio-em-lote-sem-pausa', self.nos_tipo('splitInBatches')[0].get('name'),
                         'Envio em lote sem pausa entre os lotes.',
                         'Coloque um Wait entre os lotes e acompanhe o limite diário e a qualidade do número no WhatsApp.', '10.3')
        return self

    def destino_do_item(self, n):
        """o envio vai para um contato que vem dos dados (e não para um número fixo do operador)"""
        s = texto(n.get('parameters', {}))
        for m in re.finditer(r'(?:chatId|chat_id|\bto\b|phone|telefone|number|recipient)\\?"?\s*:\s*([^,}]{0,120})', s, re.I):
            valor = m.group(1)
            if re.search(r'\$json|\$node|\$\(', valor) and '$env' not in valor:
                return True
        return False

    def ferramenta(self, t):
        p = t.get('parameters') or {}
        nome = t.get('name')
        desc = p.get('toolDescription') or p.get('description') or ''
        if len(str(desc).strip()) < 40:
            self.add('media', 'contrato-de-ferramenta', nome,
                     'Ferramenta sem descrição clara para o modelo (%s).' % ('vazia' if not str(desc).strip() else 'só %d caracteres' % len(str(desc).strip())),
                     'Descreva o que ela retorna, quando usar e quando NÃO usar. É esse texto que o modelo lê para decidir.', '4.3')
        if re.fullmatch(r'(buscar|get|consultar|tool|ferramenta|api|dados|http)[\s_-]*(dados|data|info)?\d*', str(nome or '').strip(), re.I):
            self.add('baixa', 'nome-de-ferramenta', nome, 'Nome genérico de ferramenta.',
                     'Use um nome que diga quando usar, como buscar_pedidos_por_cpf_do_cliente.', '4.3')
        metodo = str(p.get('method') or '').upper()
        if metodo in ('POST', 'PUT', 'PATCH', 'DELETE') or re.search(r'(cancel|cobr|pag|exclu|delet|reembols|transfer)', str(nome) + str(desc), re.I):
            self.add('info', 'ferramenta-de-acao', nome,
                     'Ferramenta que muda estado em outro sistema.',
                     'Classifique o risco (baixo, médio, alto). Nas de risco alto, use portão duplo (validação independente dos parâmetros) ou aprovação assíncrona, e registre em log imutável.',
                     '4.5, 11.3 e 11.4')


def carregar(caminhos):
    arqs = []
    for c in caminhos:
        if os.path.isdir(c):
            arqs += sorted(os.path.join(c, f) for f in os.listdir(c) if f.endswith('.json'))
        else:
            arqs.append(c)
    out = []
    for a in arqs:
        try:
            wf = json.load(open(a, encoding='utf-8'))
        except Exception as e:  # noqa: BLE001
            out.append((a, None, 'não consegui ler o JSON: %s' % e))
            continue
        if not isinstance(wf, dict) or 'nodes' not in wf:
            out.append((a, None, 'não parece um workflow do n8n (sem "nodes")'))
            continue
        out.append((a, wf, None))
    return out


def relatorio_md(resultados):
    linhas = ['# Revisão de workflows n8n', '',
              'Baseada no *Guia Enterprise de Boas Práticas para Agentes de IA*. Cada ponto traz o capítulo onde o assunto é tratado.', '']
    tot = {k: 0 for k in SEV}
    for r in resultados:
        for a in r['achados']:
            tot[a['severidade']] += 1
    linhas.append('**Resumo:** %d alta, %d média, %d baixa, %d para conferir, em %d workflow(s).' % (tot['alta'], tot['media'], tot['baixa'], tot['info'], len(resultados)))
    linhas.append('')
    for r in resultados:
        linhas.append('## %s' % os.path.basename(r['arquivo']))
        if r.get('erro'):
            linhas += ['', '> ' + r['erro'], '']
            continue
        linhas.append('%s · %d nós' % (r.get('nome') or '(sem nome)', r['nos']))
        linhas.append('')
        if not r['achados']:
            linhas += ['Nenhum ponto encontrado pelas regras automáticas. Confira os critérios que pedem leitura humana (escopo, tolerância a erro, LGPD).', '']
            continue
        linhas.append('| Severidade | Nó | Problema | O que fazer | Capítulo |')
        linhas.append('|---|---|---|---|---|')
        for a in sorted(r['achados'], key=lambda x: (SEV[x['severidade']], x['no'] or '')):
            linhas.append('| %s | %s | %s | %s | %s |' % (ROTULO[a['severidade']], (a['no'] or '').replace('|', '/'), a['problema'].replace('|', '/'),
                                                     a['fazer'].replace('|', '/'), a['capitulo']))
        linhas.append('')
    return '\n'.join(linhas)


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    resultados = []
    for caminho, wf, erro in carregar(args):
        if erro:
            resultados.append({'arquivo': caminho, 'erro': erro, 'achados': [], 'nos': 0})
            continue
        rv = Revisao(caminho, wf).rodar()
        resultados.append({'arquivo': caminho, 'nome': wf.get('name'), 'nos': len(rv.nos), 'achados': rv.achados})
    if '--json' in argv:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
    else:
        print(relatorio_md(resultados))
    return 1 if any(a['severidade'] == 'alta' for r in resultados for a in r['achados']) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
