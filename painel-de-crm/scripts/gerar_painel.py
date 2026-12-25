"""Gera o painel de CRM em uma página HTML única, sem dependências e sem API.

Uso:
    python3 -I gerar_painel.py --vendas vendas.csv [--base base.csv] [--funil funil.csv]
                               [--marca "Minha marca"] [--saida painel.html]
                               [--crm "email,whatsapp,sms,push,crm"]
                               [--faixas "email=20:10,whatsapp=40:20"]

vendas.csv: data, origem, receita, pedidos (aceita o export do GA4 com
            Data, Origem/mídia da sessão, Receita total, Transações).
base.csv:   data, canal, novos, descadastros, contatos, ativos (opcional).
funil.csv:  etapa, elegiveis, cobertos (opcional).

Período atual = últimos 30 dias até a data mais recente das vendas.
Comparação = os 30 dias anteriores a esse período.
"""
import argparse
import csv
import datetime as dt
import html
import io
import json
import re
import sys
import unicodedata
from collections import defaultdict

APELIDOS = {
    'data': ['data', 'date', 'dia'],
    'origem': ['origem', 'origem/midia da sessao', 'origem / midia da sessao', 'session source / medium',
               'session source/medium', 'origem/midia', 'source / medium', 'canal', 'utm_source'],
    'receita': ['receita', 'receita total', 'total revenue', 'receita de compra', 'purchase revenue', 'revenue'],
    'pedidos': ['pedidos', 'transacoes', 'transactions', 'compras', 'purchases', 'ecommerce purchases'],
    'canal': ['canal', 'channel'],
    'novos': ['novos', 'contatos novos', 'new'],
    'descadastros': ['descadastros', 'unsubscribes', 'opt-out', 'optout'],
    'contatos': ['contatos', 'base', 'total', 'contatos totais'],
    'ativos': ['ativos', 'contatos ativos', 'active'],
    'etapa': ['etapa', 'stage'],
    'elegiveis': ['elegiveis', 'clientes elegiveis', 'eligible'],
    'cobertos': ['cobertos', 'clientes cobertos', 'covered'],
}
FAIXAS_PADRAO = {'email': (20, 10), 'whatsapp': (40, 20), 'sms': (10, 5), 'push': (10, 5)}
NOME_CANAL = {'email': 'E-mail', 'whatsapp': 'WhatsApp', 'sms': 'SMS', 'push': 'Push'}


def sem_acento(t):
    return ''.join(c for c in unicodedata.normalize('NFD', str(t).strip().lower()) if unicodedata.category(c) != 'Mn')


def numero(v):
    t = str(v or '').strip().replace('R$', '').replace('%', '').replace(' ', '').replace('\u00a0', '')
    if not t or t in ('-', '(notset)'):
        return 0.0
    if ',' in t and '.' in t:
        t = t.replace('.', '').replace(',', '.') if t.rfind(',') > t.rfind('.') else t.replace(',', '')
    elif ',' in t:
        t = t.replace('.', '').replace(',', '.')
    elif re.fullmatch(r'-?\d{1,3}(\.\d{3})+', t):
        t = t.replace('.', '')
    try:
        return float(t)
    except ValueError:
        return 0.0


def data(v):
    t = str(v).strip()
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%Y%m%d', '%d-%m-%Y', '%Y/%m/%d'):
        try:
            return dt.datetime.strptime(t[:10] if fmt != '%Y%m%d' else t[:8], fmt).date()
        except ValueError:
            pass
    return None


def ler(caminho, campos):
    with open(caminho, encoding='utf-8-sig') as f:
        linhas = [l for l in f if l.strip() and not l.lstrip().startswith('#')]
    amostra = ''.join(linhas[:5])
    sep = ';' if amostra.count(';') > amostra.count(',') else ','
    leitor = csv.DictReader(io.StringIO(''.join(linhas)), delimiter=sep)
    mapa = {}
    for col in leitor.fieldnames or []:
        c = sem_acento(col)
        for campo in campos:
            if campo not in mapa and c in APELIDOS[campo]:
                mapa[campo] = col
    faltam = [c for c in campos if c not in mapa]
    if faltam:
        sys.exit(f'{caminho}: não achei a(s) coluna(s) {", ".join(faltam)}. Colunas do arquivo: {", ".join(leitor.fieldnames or [])}')
    return [{c: linha.get(mapa[c], '') for c in campos} for linha in leitor]


def var(a, b):
    return None if not b else (a - b) / b * 100


def canal_de(origem, chaves):
    o = sem_acento(origem)
    for c in ('whatsapp', 'wpp', 'zap'):
        if c in o:
            return 'whatsapp'
    if 'e-mail' in o or 'email' in o or 'newsletter' in o:
        return 'email'
    for c in chaves:
        if c in o:
            return c
    return None


def brl(v):
    s = f'{v:,.0f}'.replace(',', '.')
    return f'R$ {s}'


def br(v, casas=0):
    s = f'{v:,.{casas}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def pct(v, casas=1):
    return br(v, casas) + '%'


def status(valor, bom, atencao):
    if valor >= bom:
        return 'saudavel'
    return 'atencao' if valor >= atencao else 'critico'


ROTULO = {'saudavel': 'Saudável', 'atencao': 'Atenção', 'critico': 'Crítico'}


def calcular(a):
    chaves = [sem_acento(c) for c in a.crm.split(',') if c.strip()]
    vendas = ler(a.vendas, ['data', 'origem', 'receita', 'pedidos'])
    linhas = []
    for v in vendas:
        d = data(v['data'])
        if d:
            linhas.append((d, canal_de(v['origem'], chaves), numero(v['receita']), numero(v['pedidos'])))
    if not linhas:
        sys.exit('Nenhuma linha de vendas com data válida.')
    fim = max(l[0] for l in linhas)
    ini = fim - dt.timedelta(days=29)
    ini_ant, fim_ant = ini - dt.timedelta(days=30), ini - dt.timedelta(days=1)

    def soma(d0, d1):
        r = {'receita': 0, 'pedidos': 0, 'receita_crm': 0, 'pedidos_crm': 0, 'por_canal': defaultdict(float)}
        for d, c, rec, ped in linhas:
            if d0 <= d <= d1:
                r['receita'] += rec
                r['pedidos'] += ped
                if c:
                    r['receita_crm'] += rec
                    r['pedidos_crm'] += ped
                    r['por_canal'][c] += rec
        r['ticket'] = r['receita'] / r['pedidos'] if r['pedidos'] else 0
        r['penetracao'] = r['receita_crm'] / r['receita'] * 100 if r['receita'] else 0
        return r

    atual, ant = soma(ini, fim), soma(ini_ant, fim_ant)
    meses = defaultdict(lambda: [0.0, 0.0])
    for d, c, rec, _ in linhas:
        k = d.strftime('%Y-%m')
        meses[k][0] += rec
        if c:
            meses[k][1] += rec
    mensal = [(k, v[1] / v[0] * 100 if v[0] else 0, v[1], v[0]) for k, v in sorted(meses.items())][-6:]

    faixas = dict(FAIXAS_PADRAO)
    for parte in [p for p in a.faixas.split(',') if '=' in p]:
        k, v = parte.split('=')
        bom, _, at = v.partition(':')
        faixas[sem_acento(k)] = (float(bom), float(at or float(bom) / 2))

    base = None
    if a.base:
        regs = ler(a.base, ['data', 'canal', 'novos', 'descadastros', 'contatos', 'ativos'])
        por = defaultdict(lambda: {'novos': 0, 'desc': 0, 'novos_ant': 0, 'desc_ant': 0, 'ult': None})
        for r in regs:
            d = data(r['data'])
            if not d or d > fim:
                continue
            c = canal_de(r['canal'], chaves) or sem_acento(r['canal'])
            p = por[c]
            if ini <= d <= fim:
                p['novos'] += numero(r['novos'])
                p['desc'] += numero(r['descadastros'])
            elif ini_ant <= d <= fim_ant:
                p['novos_ant'] += numero(r['novos'])
                p['desc_ant'] += numero(r['descadastros'])
            if p['ult'] is None or d >= p['ult'][0]:
                p['ult'] = (d, numero(r['contatos']), numero(r['ativos']))
        canais = []
        for c, p in sorted(por.items()):
            contatos, ativos = (p['ult'][1], p['ult'][2]) if p['ult'] else (0, 0)
            taxa = ativos / contatos * 100 if contatos else 0
            bom, at = faixas.get(c, (20, 10))
            canais.append({'canal': c, 'nome': NOME_CANAL.get(c, c.capitalize()), 'taxa': taxa,
                           'status': status(taxa, bom, at), 'bom': bom, 'atencao': at})
        tot = {k: sum(p[k] for p in por.values()) for k in ('novos', 'desc', 'novos_ant', 'desc_ant')}
        base = {'canais': canais, **tot, 'saldo': tot['novos'] - tot['desc'], 'saldo_ant': tot['novos_ant'] - tot['desc_ant']}

    funil = None
    if a.funil:
        funil = []
        for r in ler(a.funil, ['etapa', 'elegiveis', 'cobertos']):
            el, co = numero(r['elegiveis']), numero(r['cobertos'])
            cob = min(co / el * 100, 100) if el else 0
            funil.append({'etapa': r['etapa'].strip(), 'elegiveis': el, 'cobertos': co, 'cobertura': cob, 'status': status(cob, 80, 50)})

    return {'marca': a.marca, 'ini': ini, 'fim': fim, 'ini_ant': ini_ant, 'fim_ant': fim_ant,
            'atual': atual, 'ant': ant, 'mensal': mensal, 'base': base, 'funil': funil, 'ref_penetracao': a.ref_penetracao}


def acoes_e_leitura(m):
    at, an = m['atual'], m['ant']
    acoes = []

    def acao(prio, titulo, porque, tarefa):
        acoes.append({'prio': prio, 'titulo': titulo, 'porque': porque, 'tarefa': tarefa})

    v_pen = var(at['penetracao'], an['penetracao'])
    if v_pen is not None and v_pen <= -10:
        acao('Alta', 'Recuperar a receita do CRM',
             f'A penetração caiu de {pct(an["penetracao"])} para {pct(at["penetracao"])}.',
             'Comparar os envios das réguas e campanhas deste período com os 30 dias anteriores (volume, assunto, oferta, horário) e reativar o que mais vendia.')
    if at['penetracao'] < m['ref_penetracao']:
        acao('Alta', 'Montar as réguas básicas',
             f'O CRM responde por {pct(at["penetracao"])} da receita, abaixo da referência inicial de {pct(m["ref_penetracao"], 0)}.',
             'Ligar ou revisar boas-vindas, carrinho abandonado, pós-compra com recompra e reativação de quem não compra há 90 dias.')
    b = m['base']
    if b:
        v_desc = var(b['desc'], b['desc_ant'])
        if v_desc is not None and v_desc >= 20:
            acao('Alta' if b['saldo'] < 0 else 'Média', 'Revisar frequência e segmentação',
                 f'Os descadastros subiram {pct(v_desc, 0)} em relação aos 30 dias anteriores.',
                 'Ver quais envios tiveram mais descadastros, reduzir a frequência para quem não abre há 60 dias e enviar só para o segmento interessado.')
        for c in b['canais']:
            if c['status'] != 'saudavel':
                acao('Alta' if c['status'] == 'critico' else 'Média', f'Reativar a base de {c["nome"]}',
                     f'Só {pct(c["taxa"])} dos contatos de {c["nome"]} estão ativos (saudável a partir de {pct(c["bom"], 0)}).',
                     f'Enviar uma campanha de reativação para os inativos de {c["nome"]} e retirar quem continuar sem interação depois de 2 tentativas.')
    if m['funil']:
        for f in sorted(m['funil'], key=lambda x: x['cobertura']):
            if f['status'] != 'saudavel':
                acao('Alta' if f['status'] == 'critico' else 'Média', f'Cobrir a etapa "{f["etapa"]}"',
                     f'Só {pct(f["cobertura"], 0)} de quem está nessa etapa recebe alguma régua.',
                     f'Criar ou corrigir a régua da etapa "{f["etapa"]}" e conferir o gatilho de entrada.')
    v_ped_crm, v_rec = var(at['pedidos_crm'], an['pedidos_crm']), var(at['receita'], an['receita'])
    if v_ped_crm is not None and v_rec is not None and v_ped_crm < 0 <= v_rec:
        acao('Média', 'Entender por que o CRM vendeu menos',
             'A loja vendeu mais, mas os pedidos vindos do CRM caíram.',
             'Conferir se as UTMs dos envios estão corretas e se alguma régua parou de disparar.')
    v_tk = var(at['ticket'], an['ticket'])
    if v_tk is not None and v_tk <= -5:
        acao('Baixa', 'Subir o ticket médio',
             f'O ticket médio caiu {pct(-v_tk, 0)}.',
             'Testar combo ou frete grátis acima de um valor nos envios de CRM e medir o ticket por 2 semanas.')
    if not acoes:
        acao('Baixa', 'Manter e testar', 'Os números estão saudáveis.',
             'Testar um assunto ou oferta nova por semana numa régua que já funciona e comparar com a versão atual.')
    ordem = {'Alta': 0, 'Média': 1, 'Baixa': 2}
    acoes.sort(key=lambda x: ordem[x['prio']])
    acoes = acoes[:6]

    altas = sum(1 for x in acoes if x['prio'] == 'Alta')
    geral = 'critico' if altas >= 2 else ('atencao' if altas == 1 else 'saudavel')

    frases = []
    if v_rec is not None:
        v_ped, v_t = var(at['pedidos'], an['pedidos']) or 0, v_tk or 0
        if v_rec >= 0:
            motor = 'mais pedidos' if v_ped >= v_t else 'um ticket médio maior'
            frases.append(f'A receita subiu {pct(v_rec)} em relação aos 30 dias anteriores, puxada principalmente por {motor}.')
        else:
            motor = 'menos pedidos' if v_ped <= v_t else 'um ticket médio menor'
            frases.append(f'A receita caiu {pct(-v_rec)} em relação aos 30 dias anteriores, principalmente por {motor}.')
    frases.append(f'O CRM respondeu por {pct(at["penetracao"])} da receita, contra {pct(an["penetracao"])} antes.')
    if at['por_canal']:
        top = max(at['por_canal'].items(), key=lambda x: x[1])
        frases.append(f'O canal que mais vendeu foi {NOME_CANAL.get(top[0], top[0])}, com {brl(top[1])}.')
    if b:
        frases.append(f'Entraram {br(b["novos"])} contatos e saíram {br(b["desc"])}, saldo de {br(b["saldo"])}.')
        ruins = [c['nome'] for c in b['canais'] if c['status'] != 'saudavel']
        frases.append('Todos os canais estão com a base ativa em faixa saudável.' if not ruins else f'Pede atenção a base ativa de {", ".join(ruins)}.')
    return acoes, frases, geral


SVG_SUBIU = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9 9 3M4.5 3H9v4.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
SVG_CAIU = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 3l6 6M9 4.5V9H4.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ICONE = {
    'saudavel': '<svg viewBox="0 0 12 12" aria-hidden="true"><circle cx="6" cy="6" r="5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M3.8 6.2 5.3 7.6 8.3 4.6" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'atencao': '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M6 1.5 11 10.5H1Z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/><path d="M6 5v2.4M6 8.9v.1" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>',
    'critico': '<svg viewBox="0 0 12 12" aria-hidden="true"><circle cx="6" cy="6" r="5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M4.2 4.2 7.8 7.8M7.8 4.2 4.2 7.8" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>',
}


def delta(atual, anterior, menor_e_melhor=False):
    v = var(atual, anterior)
    if v is None:
        return '<span class="delta">sem comparação</span>'
    bom = (v <= 0) if menor_e_melhor else (v >= 0)
    return f'<span class="delta {"bom" if bom else "ruim"}">{SVG_SUBIU if v >= 0 else SVG_CAIU}{pct(abs(v))}</span>'


CSS = '''
:root{--fundo:#edf0f5;--sup:#fff;--rebaixo:#f1f4f9;--t1:#0d1424;--t2:#4c566b;--t3:#7f889c;--linha:rgba(13,20,36,.07);
--sombra:0 1px 2px rgba(16,24,40,.04),0 14px 34px -16px rgba(16,24,40,.16);
--bb-1:#eef6ff;--bb-2:#d6e9ff;--bb-3:#b4d7ff;--bb-4:#8cc1fb;--bb-forte:#3f86e6;--bb-tinta:#0b2a52;--barra:#4a94ea;
--ok:#0f8a55;--ok-s:#e5f7ee;--al:#b04a0f;--al-s:#fff3ea;--er:#c8263c;--er-s:#fff0f2;
--c1:#257de0;--c2:#f47230;--c3:#00b894;--c4:#f2a600;--c5:#ee7fac;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--fundo:#0b0f17;--sup:#151b26;--rebaixo:#1d2532;--t1:#eef2f8;--t2:#b3bccb;--t3:#8a94a6;
--linha:rgba(255,255,255,.07);--sombra:0 1px 2px rgba(0,0,0,.3),0 14px 34px -18px rgba(0,0,0,.6);
--bb-1:#2a4f7f;--bb-2:#1f416d;--bb-3:#18345a;--bb-4:#122a4a;--bb-forte:#8cc1fb;--bb-tinta:#eaf4ff;--barra:#6eaaf2;
--ok:#4fd69c;--ok-s:rgba(79,214,156,.14);--al:#f3c15a;--al-s:rgba(243,193,90,.14);--er:#ff7b8c;--er-s:rgba(255,123,140,.14);
--c1:#338ced;--c2:#e76624;--c3:#00a888;--c4:#d28e05;--c5:#e24d8b;color-scheme:dark}}
*{box-sizing:border-box}
body{margin:0;background:var(--fundo);color:var(--t1);font:15px/1.5 "Plus Jakarta Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1200px;margin:0 auto;padding:32px 24px 56px;display:flex;flex-direction:column;gap:14px}
button{font:inherit;cursor:pointer;border:0}
button:focus-visible,.coluna:focus-visible{outline:2px solid var(--bb-forte);outline-offset:3px}
.topo{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap}
h1{font-size:28px;font-weight:750;letter-spacing:-.025em;margin:0;line-height:1.15}
.sub{color:var(--t2);font-size:14px;margin:4px 0 0;max-width:620px}
.btn{display:inline-flex;align-items:center;gap:8px;border-radius:999px;font-size:14px;font-weight:650;padding:10px 18px;min-height:40px;transition:transform 160ms ease}
.btn:hover{transform:translateY(-1px)}.btn svg{width:16px;height:16px}
.btn-bb{background:linear-gradient(135deg,var(--bb-2),var(--bb-4));color:var(--bb-tinta);box-shadow:0 10px 24px -14px rgba(63,134,230,.8)}
.periodo{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:6px}
.periodo strong{font-size:17px;font-weight:700}.periodo span{font-size:13px;color:var(--t3)}
.pulso{width:8px;height:8px;border-radius:50%;background:var(--bb-forte);animation:pulso 2.4s ease-out infinite;flex-shrink:0}
@keyframes pulso{0%{box-shadow:0 0 0 0 color-mix(in srgb,var(--bb-forte) 50%,transparent)}80%,100%{box-shadow:0 0 0 9px transparent}}
@media (prefers-reduced-motion:reduce){.pulso{animation:none}}
.secao{font-size:16px;font-weight:700;margin:14px 0 0}
.grade4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.grade3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.grade21{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);gap:14px;align-items:start}
.coluna-d{display:flex;flex-direction:column;gap:14px}
@media(max-width:980px){.grade4{grid-template-columns:repeat(2,minmax(0,1fr))}.grade21,.grade3{grid-template-columns:1fr}}
@media(max-width:520px){.grade4{gap:10px}main{padding:22px 14px 40px}}
.card{background:var(--sup);border-radius:28px;box-shadow:var(--sombra);padding:22px;min-width:0;position:relative;overflow:hidden}
.card-t{font-size:16px;font-weight:700;margin:0;text-align:center}.card-s{font-size:13px;color:var(--t2);margin:2px 0 0;text-align:center}
.stat{display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px;padding:20px 18px 18px}
.stat::before{content:"";position:absolute;inset:0 0 auto;height:90px;background:radial-gradient(60% 90% at 50% 0,var(--bb-1),transparent);pointer-events:none}
.ico{position:relative;width:42px;height:42px;border-radius:14px;display:grid;place-items:center;background:var(--sup);color:var(--bb-forte);box-shadow:0 0 0 1px var(--linha),0 6px 14px -8px rgba(16,24,40,.25);margin-bottom:6px}
.ico svg{width:20px;height:20px}
.selo-d{position:absolute;top:14px;right:14px;display:inline-flex;align-items:center;gap:3px;font-size:11.5px;font-weight:700;padding:4px 9px;border-radius:999px;font-variant-numeric:tabular-nums}
.selo-d svg{width:11px;height:11px}.selo-d.bom{background:var(--ok-s);color:var(--ok)}.selo-d.ruim{background:var(--er-s);color:var(--er)}
.stat .rot{position:relative;font-size:13.5px;font-weight:650;color:var(--t2)}
.stat .num{position:relative;font-size:clamp(22px,2.6vw,30px);font-weight:750;letter-spacing:-.02em;line-height:1.05;white-space:nowrap;font-variant-numeric:tabular-nums}
.stat .ctx{position:relative;font-size:12.5px;color:var(--t3)}
.heroi{background:linear-gradient(150deg,var(--bb-1) 0%,var(--bb-3) 60%,var(--bb-4) 100%);color:var(--bb-tinta);box-shadow:0 22px 44px -22px rgba(63,134,230,.75)}
.heroi::before{background:radial-gradient(60% 90% at 50% 0,rgba(255,255,255,.6),transparent)}
.heroi .rot,.heroi .ctx{color:color-mix(in srgb,var(--bb-tinta) 78%,transparent)}
.heroi .ico{background:rgba(255,255,255,.6);color:var(--bb-tinta);box-shadow:none}
.heroi .selo-d{background:rgba(255,255,255,.65);color:var(--bb-tinta)}
.mes-det{text-align:center;margin-top:18px}.mes-det small{display:block;font-size:12.5px;color:var(--t2)}
.mes-det strong{display:block;font-size:26px;font-weight:750;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.grafico{display:flex;gap:10px;height:220px;margin-top:16px}
.coluna{flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;outline:none;border-radius:14px;cursor:pointer;padding:0;background:none;color:inherit;min-width:0}
.trilho{flex:1;width:100%;background:var(--rebaixo);border-radius:14px;display:flex;flex-direction:column;justify-content:flex-end;overflow:hidden}
.barra-fill{display:block;width:100%;background:linear-gradient(180deg,var(--bb-3),var(--barra));border-radius:14px}
.coluna[aria-pressed="true"] .barra-fill{background:var(--t1)}
.coluna:hover .barra-fill{filter:brightness(.96)}
.eixo{font-size:12px;color:var(--t2);font-weight:600}
.dica{max-width:260px;position:fixed;pointer-events:none;background:var(--t1);color:var(--sup);padding:6px 10px;border-radius:10px;font-size:13px;z-index:9}
.nota{font-size:12px;color:var(--t3);margin-top:10px;text-align:center}
details summary{cursor:pointer;font-size:12.5px;color:var(--t2);margin-top:12px}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:8px 4px;border-bottom:1px solid var(--linha)}th{color:var(--t3);font-weight:600;font-size:11.5px;letter-spacing:.06em;text-transform:uppercase}
td{white-space:nowrap}td:first-child{white-space:normal}
.anel-wrap{display:flex;flex-direction:column;align-items:center;text-align:center}
.anel{position:relative;width:132px;height:132px;margin:4px 0 12px}
.anel svg{width:100%;height:100%;transform:rotate(-90deg)}
.anel .fundo-a{fill:none;stroke:var(--rebaixo);stroke-width:12}
.anel .frente-a{fill:none;stroke:url(#gradBB);stroke-width:12;stroke-linecap:round}
.anel-txt{position:absolute;inset:0;display:grid;place-content:center;text-align:center}
.anel-txt strong{font-size:28px;font-weight:750;letter-spacing:-.02em}.anel-txt small{font-size:12px;color:var(--t2)}
.anel-wrap p{margin:6px 0 0;font-size:13px;color:var(--t2)}.anel-wrap p b{color:var(--t1)}
.pilula{display:inline-flex;align-items:center;gap:4px;font-size:12px;font-weight:650;padding:3px 10px;border-radius:999px;white-space:nowrap}
.pilula svg{width:12px;height:12px}
.saudavel{background:var(--ok-s);color:var(--ok)}.atencao{background:var(--al-s);color:var(--al)}.critico{background:var(--er-s);color:var(--er)}
.p-Alta{background:var(--er-s);color:var(--er)}.p-Média{background:var(--al-s);color:var(--al)}.p-Baixa{background:var(--rebaixo);color:var(--t2)}
.empilhada{display:flex;gap:3px;height:12px;margin:18px 0 14px}.empilhada span{border-radius:999px;min-width:6px}
.legenda{display:grid;gap:8px}.legenda div{display:grid;grid-template-columns:auto 1fr auto auto;gap:10px;align-items:center;font-size:13px}
.legenda i{width:10px;height:10px;border-radius:50%;display:block}.legenda b{font-variant-numeric:tabular-nums}.legenda em{font-style:normal;color:var(--t2);font-variant-numeric:tabular-nums;min-width:86px;text-align:right}
.hbar{display:grid;grid-template-columns:1fr auto;gap:8px 12px;align-items:center;padding:12px 0;font-size:13.5px;font-weight:600}
.hbar+.hbar{border-top:1px solid var(--linha)}
.hbar .trilho-h{grid-column:1/-1;grid-row:2;height:10px;background:var(--rebaixo);border-radius:999px;overflow:hidden}
.hbar .trilho-h span{display:block;height:100%;border-radius:999px;background:linear-gradient(90deg,var(--bb-3),var(--barra))}
.hbar .fim{display:flex;gap:8px;align-items:center;font-weight:700;font-variant-numeric:tabular-nums}
.hbar .meta{grid-column:1/-1;font-size:12px;font-weight:400;color:var(--t3)}
.leitura p{margin:0;padding:12px 0;font-size:14px;color:var(--t1)}.leitura p+p{border-top:1px solid var(--linha)}
.acao{padding:14px 0}.acao+.acao{border-top:1px solid var(--linha)}
.acao-topo{display:flex;align-items:center;gap:10px;justify-content:space-between}
.acao-t{font-size:14px;font-weight:700}.acao p{margin:4px 0 10px;font-size:13px;color:var(--t2)}
.btn-tarefa{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:650;padding:7px 14px;border-radius:999px;background:var(--rebaixo);color:var(--t1);min-height:32px}
.btn-tarefa:hover{background:var(--bb-2);color:var(--bb-tinta)}.btn-tarefa svg{width:13px;height:13px}
.faixa{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-radius:24px;overflow:hidden;background:#0d1424;color:#fff}
.faixa div{padding:16px 12px;text-align:center}.faixa div+div{border-left:1px solid rgba(255,255,255,.08)}
.faixa strong{display:block;font-size:24px;font-weight:750;font-variant-numeric:tabular-nums}.faixa small{font-size:12px;color:rgba(255,255,255,.7)}
.faixa .f1{background:linear-gradient(150deg,var(--bb-2),var(--bb-4));color:var(--bb-tinta)}.faixa .f1 small{color:color-mix(in srgb,var(--bb-tinta) 78%,transparent)}
@media (prefers-color-scheme:dark){.heroi .ico,.heroi .selo-d{background:rgba(255,255,255,.12)}.faixa{background:#1d2532}}
@media(max-width:520px){.selo-d{position:relative;top:auto;right:auto;order:5;margin-top:2px}}
@media(max-width:620px){.faixa{grid-template-columns:repeat(2,1fr)}.faixa div:nth-child(3){border-left:0}}
.aviso{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:var(--t1);color:var(--sup);padding:10px 16px;border-radius:999px;font-size:14px;z-index:10}
footer{padding:4px 8px}footer details{font-size:13px;color:var(--t2)}footer li{margin:4px 0}
'''

JS = '''
const dica=document.querySelector('.dica');
const det=document.querySelector('.mes-det');
function escolhe(b){document.querySelectorAll('.coluna').forEach(c=>c.setAttribute('aria-pressed',c===b?'true':'false'));
 if(det){det.querySelector('small').textContent=b.dataset.mes;det.querySelector('strong').textContent=b.dataset.valor;det.querySelector('span').textContent=b.dataset.extra}}
document.querySelectorAll('.coluna').forEach(b=>{
 const mostra=(x,y)=>{dica.textContent=b.dataset.dica;dica.hidden=false;const w=dica.offsetWidth;dica.style.left=Math.max(8,Math.min(x+12,innerWidth-w-8))+'px';dica.style.top=Math.max(8,y-48)+'px'};
 b.addEventListener('mousemove',e=>mostra(e.clientX,e.clientY));
 b.addEventListener('mouseleave',()=>dica.hidden=true);
 b.addEventListener('click',()=>escolhe(b));
 b.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();escolhe(b)}});
 b.addEventListener('focus',()=>{const r=b.getBoundingClientRect();mostra(r.left+r.width/2,r.top+40)});
 b.addEventListener('blur',()=>dica.hidden=true);
});
function aviso(t){const a=document.createElement('div');a.className='aviso';a.setAttribute('role','status');a.textContent=t;document.body.appendChild(a);setTimeout(()=>a.remove(),2400)}
document.querySelectorAll('[data-tarefa]').forEach(b=>b.addEventListener('click',async()=>{
 const t=JSON.parse(b.dataset.tarefa);const txt=t.titulo+'\\nPrioridade: '+t.prio+'\\nPor quê: '+t.porque+'\\nO que fazer: '+t.tarefa;
 try{await navigator.clipboard.writeText(txt);aviso('Tarefa copiada, cole no seu quadro de tarefas')}catch(e){window.prompt('Copie a tarefa:',txt)}
}));
const baixar=document.getElementById('baixar');
if(baixar)baixar.addEventListener('click',()=>{
 const linhas=[['Título','Prioridade','Por quê','O que fazer']].concat(TAREFAS.map(t=>[t.titulo,t.prio,t.porque,t.tarefa]));
 const csv=linhas.map(l=>l.map(c=>'"'+String(c).replace(/"/g,'""')+'"').join(',')).join('\\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\\ufeff'+csv],{type:'text/csv'}));a.download='tarefas-crm.csv';a.click();
});
'''

IC = {
    'receita': '<rect x="3" y="6" width="18" height="13" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M3 10h18M16 14.5h2" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
    'pedidos': '<path d="M5 7h14l-1.2 11.2a2 2 0 0 1-2 1.8H8.2a2 2 0 0 1-2-1.8Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M9 7a3 3 0 0 1 6 0" fill="none" stroke="currentColor" stroke-width="1.7"/>',
    'ticket': '<path d="M4 8a2 2 0 0 0 0 4v4h16v-4a2 2 0 0 1 0-4V4H4Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" transform="translate(0 2)"/><path d="M10 7v10" stroke="currentColor" stroke-width="1.7" stroke-dasharray="2 2.2"/>',
    'crm': '<path d="M4 6.5 12 12l8-5.5M4 6h16v12H4Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    'novos': '<circle cx="10" cy="9" r="3.3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M4 19c.8-3 3.2-4.6 6-4.6s5.2 1.6 6 4.6M18 8v5M15.5 10.5h5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
    'saiu': '<circle cx="10" cy="9" r="3.3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M4 19c.8-3 3.2-4.6 6-4.6s5.2 1.6 6 4.6M15.5 10.5h5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
    'saldo': '<path d="M4 17 9.5 11.5l3.5 3.5L20 8M15 8h5v5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
    'baixar': '<path d="M12 4v11M7.5 10.5 12 15l4.5-4.5M5 19h14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    'mais': '<path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
}


def svg(nome):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{IC[nome]}</svg>'


def selo_delta(atual, anterior, menor_e_melhor=False):
    v = var(atual, anterior)
    if v is None:
        return ''
    bom = (v <= 0) if menor_e_melhor else (v >= 0)
    return f'<span class="selo-d {"bom" if bom else "ruim"}">{SVG_SUBIU if v >= 0 else SVG_CAIU}{pct(abs(v))}</span>'


def stat(icone, rotulo, valor, ctx, d='', heroi=False):
    return (f'<div class="card stat{" heroi" if heroi else ""}">{d}<span class="ico">{svg(icone)}</span>'
            f'<span class="rot">{rotulo}</span><span class="num">{valor}</span><span class="ctx">{ctx}</span></div>')


def selo(st):
    return f'<span class="pilula {st}">{ICONE[st]}{ROTULO[st]}</span>'


def grafico(mensal, fim):
    if not mensal:
        return ''
    maxv = max(max(p for _, p, _, _ in mensal), 1)
    meses = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']
    ultimo_dia = (fim.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
    parcial = fim != ultimo_dia
    n = len(mensal)
    cols = []
    for i, (k, p, crm, tot) in enumerate(mensal):
        nome = meses[int(k[5:]) - 1]
        rot = nome.capitalize()
        rotulo_mes = f'{rot} {k[:4]}' + (f' · até {fim.strftime("%d/%m")}' if parcial and i == n - 1 else '')
        extra = f'{brl(crm)} do CRM de {brl(tot)}'
        dica = f'{rotulo_mes}: {pct(p)} · {extra}'
        cols.append(f'<button type="button" class="coluna" aria-pressed="{"true" if i == n - 1 else "false"}" data-dica="{html.escape(dica)}" '
                    f'data-mes="{html.escape(rotulo_mes)}" data-valor="{pct(p)}" data-extra="{html.escape(extra)}" aria-label="{html.escape(dica)}">'
                    f'<span class="trilho"><span class="barra-fill" style="height:{max(p / maxv * 100, 3):.1f}%"></span></span>'
                    f'<span class="eixo">{rot}</span></button>')
    k, p, crm, tot = mensal[-1]
    ult = f'{meses[int(k[5:]) - 1].capitalize()} {k[:4]}' + (f' · até {fim.strftime("%d/%m")}' if parcial else '')
    linhas = ''.join(f'<tr><td>{meses[int(kk[5:]) - 1]}/{kk[:4]}</td><td>{pct(pp)}</td><td>{brl(cc)}</td><td>{brl(tt)}</td></tr>' for kk, pp, cc, tt in mensal)
    return (f'<div class="mes-det" aria-live="polite"><small>{ult}</small><strong>{pct(p)}</strong><span class="card-s">{brl(crm)} do CRM de {brl(tot)}</span></div>'
            f'<div class="grafico" role="group" aria-label="Penetração do CRM mês a mês">{"".join(cols)}</div>'
            f'<div class="dica" role="status" hidden></div>'
            f'<details><summary>Ver em tabela</summary><table><thead><tr><th>Mês</th><th>Penetração</th><th>Receita do CRM</th><th>Receita total</th></tr></thead><tbody>{linhas}</tbody></table></details>')


def gerar(m):
    at, an = m['atual'], m['ant']
    acoes, frases, geral = acoes_e_leitura(m)
    f = lambda d: d.strftime('%d/%m/%Y')
    numeros = ''.join([
        stat('receita', 'Receita', brl(at['receita']), f'antes: {brl(an["receita"])}', selo_delta(at['receita'], an['receita'])),
        stat('pedidos', 'Pedidos', br(at['pedidos']), f'antes: {br(an["pedidos"])}', selo_delta(at['pedidos'], an['pedidos'])),
        stat('ticket', 'Ticket médio', brl(at['ticket']), f'antes: {brl(an["ticket"])}', selo_delta(at['ticket'], an['ticket'])),
        stat('crm', 'Receita do CRM', brl(at['receita_crm']), f'{br(at["pedidos_crm"])} pedidos vieram do CRM', selo_delta(at['receita_crm'], an['receita_crm']), True),
    ])

    v_pen = var(at['penetracao'], an['penetracao'])
    p = max(min(at['penetracao'], 100), 0)
    circ = 2 * 3.14159 * 54
    anel = (f'<div class="card anel-wrap"><div class="anel"><svg viewBox="0 0 132 132" aria-hidden="true">'
            f'<defs><linearGradient id="gradBB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--bb-4)"/><stop offset="1" stop-color="var(--bb-forte)"/></linearGradient></defs>'
            f'<circle class="fundo-a" cx="66" cy="66" r="54"/><circle class="frente-a" cx="66" cy="66" r="54" stroke-dasharray="{circ * p / 100:.1f} {circ:.1f}"/></svg>'
            f'<div class="anel-txt"><strong>{pct(at["penetracao"])}</strong><small>do total</small></div></div>'
            f'<h3 class="card-t">Penetração do CRM</h3>'
            f'<p>Receita do CRM ÷ receita total. Antes: <b>{pct(an["penetracao"])}</b>'
            + (f', {"subiu" if v_pen >= 0 else "caiu"} {pct(abs(v_pen))}.' if v_pen is not None else '.') + '</p></div>')

    canais = ''
    if at['por_canal']:
        tot_crm = at['receita_crm'] or 1
        ordem = sorted(at['por_canal'].items(), key=lambda x: -x[1])
        cores = ['var(--c1)', 'var(--c2)', 'var(--c3)', 'var(--c4)', 'var(--c5)']
        barra = ''.join(f'<span style="flex:{v:.0f};background:{cores[i % 5]}" title="{NOME_CANAL.get(c, c)}"></span>' for i, (c, v) in enumerate(ordem))
        leg = ''.join(f'<div><i style="background:{cores[i % 5]}"></i><span>{NOME_CANAL.get(c, c.capitalize())}</span><b>{pct(v / tot_crm * 100, 0)}</b><em>{brl(v)}</em></div>' for i, (c, v) in enumerate(ordem))
        canais = f'<div class="card"><h3 class="card-t">De onde veio a receita do CRM</h3><p class="card-s">Últimos 30 dias</p><div class="empilhada" role="img" aria-label="Receita do CRM por canal">{barra}</div><div class="legenda">{leg}</div></div>'

    leitura = ''.join(f'<p>{html.escape(x)}</p>' for x in frases)
    acoes_html = ''.join(
        f'<div class="acao"><div class="acao-topo"><span class="acao-t">{html.escape(a["titulo"])}</span><span class="pilula p-{a["prio"]}">{a["prio"]}</span></div>'
        f'<p>{html.escape(a["porque"])} {html.escape(a["tarefa"])}</p>'
        f'<button type="button" class="btn-tarefa" data-tarefa="{html.escape(json.dumps(a, ensure_ascii=False))}">{svg("mais")}Criar tarefa</button></div>' for a in acoes)

    base_html = ''
    b = m['base']
    if b:
        ativos = ''.join(f'<div class="hbar"><span>{c["nome"]}</span><span class="fim">{pct(c["taxa"])} {selo(c["status"])}</span>'
                         f'<span class="trilho-h"><span style="width:{min(c["taxa"], 100):.0f}%"></span></span><span class="meta">contatos ativos · saudável a partir de {pct(c["bom"], 0)}</span></div>' for c in b['canais'])
        base_html = (f'<h2 class="secao">Base de contatos</h2><div class="grade21"><div class="grade3">'
                     + stat('novos', 'Contatos novos', br(b['novos']), f'antes: {br(b["novos_ant"])}', selo_delta(b['novos'], b['novos_ant']))
                     + stat('saiu', 'Descadastros', br(b['desc']), f'antes: {br(b["desc_ant"])}', selo_delta(b['desc'], b['desc_ant'], True))
                     + stat('saldo', 'Saldo', br(b['saldo']), 'novos menos descadastros', '')
                     + f'</div><div class="card"><h3 class="card-t">Contatos ativos por canal</h3><p class="card-s">Abriram, clicaram ou responderam em 30 dias</p>{ativos}</div></div>')

    funil_html = ''
    if m['funil']:
        etapas = ''.join(f'<div class="hbar"><span>{html.escape(e["etapa"])}</span><span class="fim">{pct(e["cobertura"], 0)} {selo(e["status"])}</span>'
                         f'<span class="trilho-h"><span style="width:{e["cobertura"]:.0f}%"></span></span><span class="meta">{br(e["cobertos"])} de {br(e["elegiveis"])} clientes recebem régua</span></div>' for e in m['funil'])
        funil_html = f'<div class="card"><h3 class="card-t">Cobertura do funil</h3><p class="card-s">Quanto de cada etapa da jornada recebe alguma régua</p>{etapas}</div>'

    altas = sum(1 for a in acoes if a['prio'] == 'Alta')
    etapas_ruins = sum(1 for e in (m['funil'] or []) if e['status'] != 'saudavel')
    ativos_tot = f'{pct(sum(c["taxa"] for c in b["canais"]) / len(b["canais"]), 0)}' if b and b['canais'] else '–'
    faixa = (f'<div class="faixa"><div class="f1"><strong>{pct(at["penetracao"], 0)}</strong><small>da receita veio do CRM</small></div>'
             f'<div><strong>{br(at["pedidos_crm"])}</strong><small>pedidos do CRM</small></div>'
             f'<div><strong>{altas}</strong><small>ações de prioridade alta</small></div>'
             f'<div><strong>{etapas_ruins if m["funil"] else ativos_tot}</strong><small>{"etapas pedindo atenção" if m["funil"] else "média de contatos ativos"}</small></div></div>')

    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Painel de CRM · {html.escape(m["marca"])}</title><style>{CSS}</style></head><body><main>
<header class="topo"><div><h1>Painel de CRM · {html.escape(m["marca"])}</h1>
<p class="sub">Quanto da receita veio do CRM, como está a base, o que mudou e o que fazer agora.</p>
<div class="periodo"><span class="pulso" aria-hidden="true"></span><strong>{f(m["ini"])} a {f(m["fim"])}</strong><span>comparado a {f(m["ini_ant"])} a {f(m["fim_ant"])}</span>{selo(geral)}</div></div>
<button type="button" class="btn btn-bb" id="baixar">{svg("baixar")}Baixar tarefas</button></header>
<h2 class="secao">Receita</h2><div class="grade4">{numeros}</div>
<h2 class="secao">CRM</h2>
<div class="grade21"><div class="card"><h3 class="card-t">Penetração do CRM por mês</h3><p class="card-s">Últimos meses. Toque numa barra para ver o mês.</p>{grafico(m["mensal"], m["fim"])}</div>
<div class="coluna-d">{anel}{canais}</div></div>
<div class="grade21"><div class="card leitura"><h3 class="card-t">Leitura do período</h3><p class="card-s">O que mudou nos números e por quê</p>{leitura}</div>
<div class="card"><h3 class="card-t">O que fazer</h3><p class="card-s">Por prioridade. Cada ação vira tarefa com um clique.</p>{acoes_html}</div></div>
{base_html}
{f'<h2 class="secao">Jornada</h2>{funil_html}' if funil_html else ''}
{faixa}
<footer><details><summary>Fontes e limites</summary><ul>
<li>Receita do CRM conta as vendas cuja origem foi marcada como CRM (e-mail, WhatsApp, SMS, push e as palavras configuradas). Envio sem UTM aparece como outra origem.</li>
<li>Vendas de vários canais na mesma jornada ficam com a origem que a ferramenta de análise atribuiu. É uma leitura de tendência, não uma auditoria de atribuição.</li>
<li>As faixas de saudável (penetração, base ativa e cobertura) são pontos de partida. Ajuste à realidade do seu negócio depois de 2 ou 3 meses de histórico.</li>
<li>A leitura e as ações seguem regras fixas a partir dos números. Nenhum dado sai deste arquivo.</li>
<li>Visual inspirado no Pulso, sistema de código aberto (licença MIT).</li>
<li>Gerado em {dt.date.today().strftime("%d/%m/%Y")}.</li></ul></details></footer>
</main><script>const TAREFAS={json.dumps(acoes, ensure_ascii=False)};{JS}</script></body></html>'''


def main():
    ap = argparse.ArgumentParser(description='Gera o painel de CRM em HTML')
    ap.add_argument('--vendas', required=True)
    ap.add_argument('--base')
    ap.add_argument('--funil')
    ap.add_argument('--marca', default='Minha marca')
    ap.add_argument('--saida', default='painel-crm.html')
    ap.add_argument('--crm', default='email,whatsapp,sms,push,crm')
    ap.add_argument('--faixas', default='')
    ap.add_argument('--ref-penetracao', dest='ref_penetracao', type=float, default=10.0)
    a = ap.parse_args()
    m = calcular(a)
    with open(a.saida, 'w', encoding='utf-8') as f:
        f.write(gerar(m))
    at = m['atual']
    print(f'Painel salvo em {a.saida}')
    print(f'Período {m["ini"]:%d/%m/%Y} a {m["fim"]:%d/%m/%Y} · receita {brl(at["receita"])} · CRM {pct(at["penetracao"])}')


if __name__ == '__main__':
    main()
