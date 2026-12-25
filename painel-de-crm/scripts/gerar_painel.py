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


def selo(st):
    return f'<span class="selo {st}">{ICONE[st]}{ROTULO[st]}</span>'


def delta(atual, anterior, menor_e_melhor=False):
    v = var(atual, anterior)
    if v is None:
        return '<span class="delta">sem comparação</span>'
    bom = (v <= 0) if menor_e_melhor else (v >= 0)
    return f'<span class="delta {"bom" if bom else "ruim"}">{SVG_SUBIU if v >= 0 else SVG_CAIU}{pct(abs(v))}</span> <span class="vs bloco">vs. 30 dias antes</span>'


def grafico(mensal, fim):
    if not mensal:
        return ''
    maxv = max(max(p for _, p, _, _ in mensal), 1)
    meses_pt = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']
    ultimo_dia = (fim.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
    parcial = fim != ultimo_dia
    n = len(mensal)
    destaque = {n - 1, max(range(n), key=lambda j: mensal[j][1])}
    cols = []
    for i, (k, p, crm, tot) in enumerate(mensal):
        rot = f'{meses_pt[int(k[5:]) - 1]}/{k[2:4]}' + ('*' if parcial and i == n - 1 else '')
        dica = f'{rot}: {pct(p)} · CRM {brl(crm)} de {brl(tot)}'
        val = f'<span class="valor">{pct(p)}</span>' if i in destaque else '<span class="valor"></span>'
        cols.append(f'<div class="coluna barra" tabindex="0" data-dica="{html.escape(dica)}" aria-label="{html.escape(dica)}">'
                    f'<div class="trilho">{val}<span class="barra-fill" style="height:{max(p / maxv * 100, 1.5):.1f}%"></span></div>'
                    f'<span class="eixo">{rot}</span></div>')
    nota = f'<div class="fonte">* mês em andamento, até {fim.strftime("%d/%m")}</div>' if parcial else ''
    linhas = ''.join(f'<tr><td>{meses_pt[int(k[5:]) - 1]}/{k[:4]}</td><td>{pct(p)}</td><td>{brl(c)}</td><td>{brl(t)}</td></tr>' for k, p, c, t in mensal)
    return (f'<div class="grafico" role="group" aria-label="Penetração do CRM mês a mês">{"".join(cols)}</div>{nota}'
            f'<div class="dica" role="status" hidden></div>'
            f'<details class="tabela"><summary>Ver em tabela</summary><table><thead><tr><th>Mês</th><th>Penetração</th><th>Receita do CRM</th><th>Receita total</th></tr></thead><tbody>{linhas}</tbody></table></details>')


CSS = '''
:root{--fundo:#f6f5f2;--cartao:#fff;--borda:#e4e2dc;--texto:#191919;--suave:#666;--serie:#6a4ce2;
--bom:#17752b;--ruim:#b42f30;--ok-bg:#e8f5ea;--at-bg:#fdf3dc;--at:#8a5a00;--cr-bg:#fbe7e6;
--alta:#b42f30;--media:#8a5a00;--baixa:#555;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--fundo:#121212;--cartao:#191919;--borda:#2e2e2e;--texto:#efefef;--suave:#9c9c9c;
--serie:#9887ef;--bom:#4cc764;--ruim:#f07373;--ok-bg:#16301b;--at-bg:#3a2e12;--at:#f2c35a;--cr-bg:#3d1b1b;
--alta:#f07373;--media:#f2c35a;--baixa:#bbb;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--fundo);color:var(--texto);
font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 20px 48px;display:grid;gap:16px}
header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:8px}
h1{font-size:22px;margin:0;font-weight:650}h2{font-size:15px;margin:0 0 2px;font-weight:650}
.periodo,.fonte{color:var(--suave);font-size:13px}
.cartao{background:var(--cartao);border:1px solid var(--borda);border-radius:12px;padding:18px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}@media(max-width:480px){.kpis{grid-template-columns:1fr 1fr;gap:8px}.cartao{padding:14px}}
.kpi .rot{color:var(--suave);font-size:13px}.kpi .num{font-size:clamp(19px,5vw,24px);white-space:nowrap;font-weight:650;margin:4px 0;font-variant-numeric:tabular-nums}
.kpi.destaque{border-color:var(--serie)}.kpi small{display:block;color:var(--suave);font-size:12px;margin-top:4px}
.delta{display:inline-flex;align-items:center;gap:3px;font-size:13px;font-weight:600;font-variant-numeric:tabular-nums}
.delta svg{width:12px;height:12px}.delta.bom{color:var(--bom)}.delta.ruim{color:var(--ruim)}.vs{color:var(--suave);font-size:13px}.vs.bloco{display:block;font-size:12px}
.duas{display:grid;grid-template-columns:1.2fr 1fr;gap:16px;align-items:start}@media(max-width:860px){.duas{grid-template-columns:1fr}}
.grafico{display:flex;gap:8px;align-items:stretch;height:200px;margin-top:16px;border-bottom:0}
.coluna{flex:1;display:flex;flex-direction:column;align-items:center;gap:6px;outline:none;cursor:default;border-radius:8px}
.coluna:focus-visible{outline:2px solid var(--serie);outline-offset:2px}
.trilho{flex:1;width:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;border-bottom:1px solid var(--borda)}
.barra-fill{display:block;width:min(48px,60%);background:var(--serie);border-radius:4px 4px 0 0}
.coluna:hover .barra-fill,.coluna:focus .barra-fill{opacity:.8}
.valor{font-size:13px;font-weight:600;margin-bottom:4px;min-height:18px;font-variant-numeric:tabular-nums}
.eixo{font-size:12px;color:var(--suave)}
.dica{max-width:260px;position:fixed;pointer-events:none;background:var(--texto);color:var(--cartao);padding:6px 10px;border-radius:8px;font-size:13px;z-index:9}
details summary{cursor:pointer;color:var(--suave);font-size:13px;margin-top:8px}
table{width:100%;border-collapse:collapse;font-size:13px;margin-top:8px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:6px 4px;border-bottom:1px solid var(--borda)}td{white-space:nowrap}td:first-child{white-space:normal}th{color:var(--suave);font-weight:500}
.base-num{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px;margin:12px 0}
.base-num .num{font-size:20px;font-weight:650;font-variant-numeric:tabular-nums}
.linha-canal{display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-top:1px solid var(--borda)}
.selo{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;padding:2px 9px;border-radius:999px;border:1px solid currentColor}
.selo svg{width:12px;height:12px}.selo.saudavel{color:var(--bom);background:var(--ok-bg)}
.selo.atencao{color:var(--at);background:var(--at-bg)}.selo.critico{color:var(--ruim);background:var(--cr-bg)}
.etapa{padding:10px 0;border-top:1px solid var(--borda)}.etapa-topo{display:flex;justify-content:space-between;gap:8px;align-items:center}
.medidor{height:8px;background:var(--borda);border-radius:999px;margin-top:8px;overflow:hidden}
.medidor span{display:block;height:100%;background:var(--serie);border-radius:999px}
.leitura p{margin:8px 0 0}.canais-crm{margin-top:16px}.leitura-topo{display:flex;gap:8px;align-items:center}
.acao{padding:12px 0;border-top:1px solid var(--borda)}.acao:first-of-type{border-top:0}
.acao-topo{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.acao h3{font-size:14px;margin:0}
.acao p{margin:4px 0 8px;color:var(--suave);font-size:13px}
.prio{font-size:12px;font-weight:600;padding:1px 8px;border-radius:999px;border:1px solid currentColor}
.prio.Alta{color:var(--alta)}.prio.Média{color:var(--media)}.prio.Baixa{color:var(--baixa)}
button{font:inherit;font-size:13px;font-weight:600;color:var(--texto);background:var(--cartao);border:1px solid var(--borda);
border-radius:8px;padding:6px 12px;cursor:pointer;min-height:32px}button:hover{border-color:var(--suave)}
button:focus-visible{outline:2px solid var(--serie);outline-offset:2px}
.acoes-rodape{display:flex;justify-content:flex-end;margin-top:8px}
.aviso{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:var(--texto);color:var(--cartao);padding:10px 16px;border-radius:10px;font-size:14px}
footer details{font-size:13px;color:var(--suave)}footer li{margin:4px 0}
'''

JS = '''
const dica=document.querySelector('.dica');
document.querySelectorAll('.barra').forEach(b=>{
 const mostra=(x,y)=>{dica.textContent=b.dataset.dica;dica.hidden=false;const w=dica.offsetWidth;dica.style.left=Math.max(8,Math.min(x+12,innerWidth-w-8))+'px';dica.style.top=Math.max(8,y-48)+'px'};
 b.addEventListener('mousemove',e=>mostra(e.clientX,e.clientY));
 b.addEventListener('mouseleave',()=>dica.hidden=true);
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


def gerar(m):
    at, an = m['atual'], m['ant']
    acoes, frases, geral = acoes_e_leitura(m)
    f = lambda d: d.strftime('%d/%m/%Y')
    kpis = [
        ('Receita', brl(at['receita']), delta(at['receita'], an['receita']), '', False),
        ('Pedidos', br(at['pedidos']), delta(at['pedidos'], an['pedidos']), '', False),
        ('Ticket médio', brl(at['ticket']), delta(at['ticket'], an['ticket']), '', False),
        ('Receita do CRM', brl(at['receita_crm']), delta(at['receita_crm'], an['receita_crm']), '', True),
        ('Penetração do CRM', pct(at['penetracao']), delta(at['penetracao'], an['penetracao']), 'Receita do CRM ÷ receita total', True),
        ('Pedidos do CRM', br(at['pedidos_crm']), delta(at['pedidos_crm'], an['pedidos_crm']), '', False),
    ]
    kpi_html = ''.join(f'<div class="cartao kpi{" destaque" if d else ""}"><div class="rot">{r}</div><div class="num">{v}</div>{dl}{f"<small>{s}</small>" if s else ""}</div>' for r, v, dl, s, d in kpis)

    base_html = ''
    b = m['base']
    if b:
        canais = ''.join(f'<div class="linha-canal"><span>{c["nome"]} <strong>{pct(c["taxa"])}</strong> ativos</span>{selo(c["status"])}</div>' for c in b['canais'])
        base_html = (f'<section class="cartao" aria-labelledby="t-base"><h2 id="t-base">Base de contatos</h2><div class="fonte">Contatos novos, descadastros e contatos ativos por canal</div>'
                     f'<div class="base-num"><div><div class="rot">Contatos novos</div><div class="num">{br(b["novos"])}</div>{delta(b["novos"], b["novos_ant"])}</div>'
                     f'<div><div class="rot">Descadastros</div><div class="num">{br(b["desc"])}</div>{delta(b["desc"], b["desc_ant"], True)}</div>'
                     f'<div><div class="rot">Saldo</div><div class="num">{br(b["saldo"])}</div><span class="vs">antes: {br(b["saldo_ant"])}</span></div></div>{canais}</section>')
    funil_html = ''
    if m['funil']:
        etapas = ''.join(f'<div class="etapa"><div class="etapa-topo"><span>{html.escape(e["etapa"])}</span><span><strong>{pct(e["cobertura"], 0)}</strong> {selo(e["status"])}</span></div>'
                         f'<div class="medidor" role="img" aria-label="{html.escape(e["etapa"])}: {pct(e["cobertura"], 0)} coberta"><span style="width:{e["cobertura"]:.0f}%"></span></div>'
                         f'<div class="fonte">{br(e["cobertos"])} de {br(e["elegiveis"])} clientes recebem régua</div></div>' for e in m['funil'])
        funil_html = f'<section class="cartao" aria-labelledby="t-funil"><h2 id="t-funil">Cobertura do funil</h2><div class="fonte">Quanto de cada etapa da jornada recebe alguma régua</div>{etapas}</section>'

    acoes_html = ''.join(
        f'<div class="acao"><div class="acao-topo"><span class="prio {a["prio"]}">{a["prio"]}</span><h3>{html.escape(a["titulo"])}</h3></div>'
        f'<p>{html.escape(a["porque"])} {html.escape(a["tarefa"])}</p>'
        f'<button type="button" data-tarefa="{html.escape(json.dumps(a, ensure_ascii=False))}">Criar tarefa</button></div>' for a in acoes)

    leitura = ''.join(f'<p>{html.escape(x)}</p>' for x in frases)
    if at['por_canal']:
        tot_crm = at['receita_crm'] or 1
        leitura += '<table class="canais-crm"><thead><tr><th>Canal do CRM</th><th>Receita</th><th>Parte do CRM</th><th>vs. 30 dias antes</th></tr></thead><tbody>' + ''.join(
            f'<tr><td>{NOME_CANAL.get(c, c.capitalize())}</td><td>{brl(v)}</td><td>{pct(v / tot_crm * 100, 0)}</td><td>{delta(v, an["por_canal"].get(c, 0)).split(" <span class")[0]}</td></tr>'
            for c, v in sorted(at['por_canal'].items(), key=lambda x: -x[1])) + '</tbody></table>'
    segunda_linha = f'<div class="duas">{base_html or ""}{funil_html or ""}</div>' if base_html and funil_html else (base_html or funil_html)
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Painel de CRM · {html.escape(m["marca"])}</title><style>{CSS}</style></head><body><main>
<header><div><h1>Painel de CRM · {html.escape(m["marca"])}</h1><div class="periodo">{f(m["ini"])} a {f(m["fim"])}, comparado com {f(m["ini_ant"])} a {f(m["fim_ant"])}</div></div>
<div class="fonte">CRM = vendas com origem em e-mail, WhatsApp e canais próprios</div></header>
<section class="kpis" aria-label="Números do período">{kpi_html}</section>
<div class="duas">
<section class="cartao leitura" aria-labelledby="t-leitura"><div class="leitura-topo"><h2 id="t-leitura">Leitura do período</h2>{selo(geral)}</div>{leitura}</section>
<section class="cartao" aria-labelledby="t-acoes"><h2 id="t-acoes">O que fazer</h2>{acoes_html}<div class="acoes-rodape"><button type="button" id="baixar">Baixar tarefas em planilha</button></div></section>
</div>
<section class="cartao" aria-labelledby="t-pen"><h2 id="t-pen">Penetração do CRM mês a mês</h2><div class="fonte">Parte da receita de cada mês que veio do CRM</div>{grafico(m["mensal"], m["fim"])}</section>
{segunda_linha}
<footer><details><summary>Fontes e limites</summary><ul>
<li>Receita do CRM conta as vendas cuja origem foi marcada como CRM (e-mail, WhatsApp, SMS, push e as palavras configuradas). Envio sem UTM aparece como outra origem.</li>
<li>Vendas de vários canais na mesma jornada ficam com a origem que a ferramenta de análise atribuiu. É uma leitura de tendência, não uma auditoria de atribuição.</li>
<li>As faixas de saudável (penetração, base ativa e cobertura) são pontos de partida. Ajuste à realidade do seu negócio depois de 2 ou 3 meses de histórico.</li>
<li>A leitura e as ações seguem regras fixas a partir dos números. Nenhum dado sai deste arquivo.</li>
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
