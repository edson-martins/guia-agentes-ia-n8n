"""Testes do revisor de workflows n8n. Uso: python3 tests/test_revisar_n8n.py"""
import copy
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(AQUI, '..', 'skills', 'revisar-workflow-n8n', 'scripts', 'revisar_n8n.py')
sys.path.insert(0, os.path.dirname(SCRIPT))
import revisar_n8n as r  # noqa: E402

OK, FALHA = [], []


def check(nome, cond, extra=''):
    (OK if cond else FALHA).append(nome)
    print(('  ok   ' if cond else '  FALHOU ') + nome + ('' if cond else '  -> ' + str(extra)[:300]))


def regras(wf):
    return sorted({a['regra'] for a in r.Revisao('x.json', wf).rodar().achados})


def no(nome, tipo, params=None, **kw):
    d = {'name': nome, 'type': tipo, 'typeVersion': kw.pop('v', 1), 'parameters': params or {}, 'position': [0, 0]}
    d.update(kw)
    return d


# um agente de atendimento feito do jeito que o livro pede
BOM = {
    'name': 'bom',
    'settings': {'errorWorkflow': 'abc', 'executionTimeout': 60},
    'nodes': [
        no('Webhook', 'n8n-nodes-base.webhook', {'path': 'msg', 'authentication': 'headerAuth'}, v=2),
        no('Dedup', 'n8n-nodes-base.redis', {'operation': 'set', 'key': '={{ "msg:" + $json.body.message_id }}', 'setMode': 'NX'}),
        no('Validacoes deterministicas', 'n8n-nodes-base.code', {'jsCode': 'if (msg.length > 1000) bloqueia; // blocklist'}),
        no('Agente', '@n8n/n8n-nodes-langchain.agent', {'options': {'maxIterations': 8, 'systemMessage': 'Você é o atendente. Quando não resolver em duas tentativas, transfira para um atendente humano.'}}, v=2),
        no('Memoria', '@n8n/n8n-nodes-langchain.memoryPostgresChat', {}),
        no('buscar_pedidos_por_cpf', '@n8n/n8n-nodes-langchain.toolWorkflow', {'description': 'Busca os pedidos do cliente pelo CPF. Use antes de responder sobre pedidos. Não use para produtos.'}),
        no('Registrar uso', 'n8n-nodes-base.postgres', {'operation': 'executeQuery', 'query': 'insert into log_agente (tokens, iteracoes) values ($1, $2)', 'options': {'queryReplacement': '={{ $json.tokens }},{{ $json.iteracoes }}'}}, v=2.5),
        no('Responder', 'n8n-nodes-base.httpRequest', {'method': 'POST', 'url': '={{ $env.API }}/send', 'options': {'timeout': 10000}}, v=4.2),
    ],
    'connections': {
        'Webhook': {'main': [[{'node': 'Dedup'}]]},
        'Dedup': {'main': [[{'node': 'Validacoes deterministicas'}]]},
        'Validacoes deterministicas': {'main': [[{'node': 'Agente'}]]},
        'Agente': {'main': [[{'node': 'Registrar uso'}]]},
        'Registrar uso': {'main': [[{'node': 'Responder'}]]},
        'Memoria': {'ai_memory': [[{'node': 'Agente'}]]},
        'buscar_pedidos_por_cpf': {'ai_tool': [[{'node': 'Agente'}]]},
    },
}

print('\n== Workflow bem feito')
rb = regras(BOM)
check('não gera nenhum achado', rb == [], rb)

print('\n== Cada regra dispara sozinha')
def variante(f):
    w = copy.deepcopy(BOM); f(w); return regras(w)

def nodo(w, nome):
    return [n for n in w['nodes'] if n['name'] == nome][0]

casos = [
    ('webhook-sem-autenticacao', lambda w: nodo(w, 'Webhook')['parameters'].pop('authentication')),
    ('workflow-de-erro', lambda w: w['settings'].pop('errorWorkflow')),
    ('timeout-do-workflow', lambda w: w['settings'].pop('executionTimeout')),
    ('sem-deduplicacao', lambda w: w['nodes'].remove(nodo(w, 'Dedup')) or w['connections'].pop('Dedup') and w['connections'].update({'Webhook': {'main': [[{'node': 'Validacoes deterministicas'}]]}})),
    ('max-iterations', lambda w: nodo(w, 'Agente')['parameters']['options'].update({'maxIterations': 30})),
    ('sem-system-message', lambda w: nodo(w, 'Agente')['parameters']['options'].update({'systemMessage': ''})),
    ('sem-criterio-escalacao', lambda w: nodo(w, 'Agente')['parameters']['options'].update({'systemMessage': 'Você responde dúvidas.'})),
    ('memoria-de-teste', lambda w: nodo(w, 'Memoria').update({'type': '@n8n/n8n-nodes-langchain.memoryBufferWindow'})),
    ('contrato-de-ferramenta', lambda w: nodo(w, 'buscar_pedidos_por_cpf')['parameters'].update({'description': 'busca'})),
    ('sem-guardrail-de-entrada', lambda w: nodo(w, 'Validacoes deterministicas').update({'name': 'Preparar', 'parameters': {'jsCode': 'return items'}}) or w['connections'].update({
        'Dedup': {'main': [[{'node': 'Preparar'}]]}, 'Preparar': w['connections'].pop('Validacoes deterministicas')})),
    ('sem-registro-de-uso', lambda w: nodo(w, 'Registrar uso')['parameters'].update({'query': 'select 1', 'options': {}})),
    ('http-sem-timeout', lambda w: nodo(w, 'Responder')['parameters'].update({'options': {}})),
    ('segredo-no-workflow', lambda w: nodo(w, 'Responder')['parameters'].update({'headerParameters': {'parameters': [{'name': 'Authorization', 'value': 'Bearer abcdefghijklmnopqrstuvwxyz123456'}]}})),
    ('webhook-caminho-dinamico', lambda w: nodo(w, 'Webhook')['parameters'].update({'path': 'cliente/:id'})),
    ('sql-com-expressao', lambda w: nodo(w, 'Registrar uso')['parameters'].update({'query': "insert into log (msg) values ('{{ $json.body.mensagem }}')"})),
]
for regra, f in casos:
    rv = variante(f)
    check('%s dispara' % regra, regra in rv, rv)

print('\n== Severidade do SQL')
w = copy.deepcopy(BOM)
nodo(w, 'Registrar uso')['parameters']['query'] = "insert into log (msg) values ('{{ $json.body.mensagem }}')"
a = [x for x in r.Revisao('x', w).rodar().achados if x['regra'] == 'sql-com-expressao'][0]
check('valor vindo do webhook é severidade alta', a['severidade'] == 'alta', a)
nodo(w, 'Registrar uso')['parameters']['query'] = 'update t set ok = true where id = {{ $json.id }}'
a = [x for x in r.Revisao('x', w).rodar().achados if x['regra'] == 'sql-com-expressao'][0]
check('valor interno é severidade média', a['severidade'] == 'media', a)
nodo(w, 'Registrar uso')['parameters']['query'] = 'select * from t where criado < {{ $now.toISO() }}'
check('data do próprio n8n não conta', 'sql-com-expressao' not in regras(w))

print('\n== Envio agendado')
ag = {'name': 'lembrete', 'settings': {'errorWorkflow': 'x'}, 'nodes': [
    no('Agenda', 'n8n-nodes-base.scheduleTrigger'),
    no('Buscar', 'n8n-nodes-base.postgres', {'operation': 'executeQuery', 'query': 'select * from agendamentos'}),
    no('Loop', 'n8n-nodes-base.splitInBatches'),
    no('Enviar', 'n8n-nodes-base.httpRequest', {'url': '={{$env.WAHA}}/api/sendText', 'jsonBody': '={{ { "chatId": $json.telefone, "text": "oi" } }}', 'options': {'timeout': 5000}})],
    'connections': {'Agenda': {'main': [[{'node': 'Buscar'}]]}, 'Buscar': {'main': [[{'node': 'Loop'}]]}, 'Loop': {'main': [[], [{'node': 'Enviar'}]]}, 'Enviar': {'main': [[{'node': 'Loop'}]]}}}
rv = regras(ag)
check('envio para contatos sem marcar o envio', 'envio-sem-marcacao' in rv and 'envio-em-lote-sem-pausa' in rv, rv)
ag2 = copy.deepcopy(ag)
ag2['nodes'][3]['parameters']['jsonBody'] = '={{ { "chatId": $env.OPERADOR, "text": "alerta " + $json.telefone } }}'
check('alerta para o operador não conta como envio a contatos', 'envio-sem-marcacao' not in regras(ag2), regras(ag2))

print('\n== Linha de comando')
import tempfile
d = tempfile.mkdtemp()
json.dump(BOM, open(os.path.join(d, 'bom.json'), 'w'))
p = subprocess.run([sys.executable, SCRIPT, d], capture_output=True, text=True)
check('pasta sem problemas sai com código 0 e relatório em markdown', p.returncode == 0 and '# Revisão de workflows n8n' in p.stdout, p.stdout[:200])
w = copy.deepcopy(BOM); w['nodes'][0]['parameters'].pop('authentication')
json.dump(w, open(os.path.join(d, 'ruim.json'), 'w'))
open(os.path.join(d, 'quebrado.json'), 'w').write('{nao e json')
p = subprocess.run([sys.executable, SCRIPT, d, '--json'], capture_output=True, text=True)
out = json.loads(p.stdout)
check('achado alto sai com código 1', p.returncode == 1)
check('arquivo inválido é reportado sem derrubar a revisão', any('não consegui ler' in (x.get('erro') or '') for x in out) and len(out) == 3, out)

print('\n%d ok, %d falharam' % (len(OK), len(FALHA)))
sys.exit(1 if FALHA else 0)
