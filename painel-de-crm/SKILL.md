---
name: painel-de-crm
description: Monta, sem programar, um painel de CRM que mostra a retenção antes de ela cair. Mostra quanto da receita vem do CRM (e-mail, WhatsApp, SMS, push), mês a mês, e a saúde da base por canal (novos, descadastros, ativos). Mostra também quanto de cada etapa da jornada recebe régua, uma leitura do que mudou e por quê, e o que fazer por prioridade, com botão para virar tarefa. Gera uma página única a partir de planilhas exportadas, sem API paga. Use para painel de CRM, dashboard de CRM, penetração do CRM, receita do CRM, saúde da base, cobertura do funil ou de réguas, relatório mensal de CRM ou retenção.
---

# Painel de CRM

Uma página só que responde 4 perguntas todo mês:
1. **Quanto da receita vem do CRM?** (penetração, mês a mês)
2. **A base está saudável?** (contatos novos, descadastros, ativos por canal)
3. **A jornada está coberta?** (quanto de cada etapa recebe alguma régua)
4. **O que fazer agora?** (leitura do período e ações por prioridade, que viram tarefa com um clique)

Qualquer pessoa consegue montar: exporta 2 ou 3 planilhas das ferramentas que já usa e a skill gera o painel. Sem programar, sem API paga, e nenhum dado sai do computador.

## Como conduzir
Fale simples, um passo por vez, e faça por ela o que der. Quem pede este painel muitas vezes não é técnico.

### Passo 1: 5 perguntas, numa mensagem só
1. Nome da marca (vai no título do painel).
2. Onde ficam as vendas por origem? (Google Analytics 4, plataforma da loja, CRM, planilha)
3. Quais canais de CRM você usa? (e-mail, WhatsApp, SMS, push) Os envios têm UTM?
4. Onde ficam os contatos? (ferramenta de e-mail, de WhatsApp, CRM) Ela mostra descadastros e contatos ativos?
5. Quais etapas da jornada você quer acompanhar? (sugestão: boas-vindas, carrinho abandonado, pós-compra e recompra, reativação, aniversário)

### Passo 2: as planilhas
Mostre só o que a pessoa precisa exportar, com o passo a passo de `references/como-exportar.md`.

| Planilha | Obrigatória | Colunas |
|---|---|---|
| `vendas.csv` | Sim | data, origem, receita, pedidos |
| `base.csv` | Não | data, canal, novos, descadastros, contatos, ativos |
| `funil.csv` | Não | etapa, elegiveis, cobertos |

O script aceita o export do GA4 do jeito que sai (linhas com `#` no topo, colunas em português ou inglês, ponto e vírgula, números no formato brasileiro e datas como `20261201`). Se faltar uma coluna, ele diz qual. Para montar `base.csv` e `funil.csv` a partir de exports diferentes, abra os arquivos, junte e confira com a pessoa antes de gerar.

### Passo 3: gerar
```bash
python3 -I scripts/gerar_painel.py --vendas vendas.csv --base base.csv --funil funil.csv --marca "Minha marca" --saida painel-crm.html
```
Opções:
- `--crm "email,whatsapp,sms,push,crm,newsletter"`: palavras da origem que contam como CRM.
- `--faixas "email=20:10,whatsapp=40:20"`: % de contatos ativos para "Saudável" e "Atenção" por canal.
- `--ref-penetracao 10`: abaixo desse %, o painel sugere montar as réguas básicas.

### Passo 4: entregar e explicar
- Abra o painel e conte, em 3 frases, o que ele mostra de mais importante.
- Mostre o botão **Criar tarefa** (copia a tarefa para colar no Trello, Notion, Asana ou ClickUp) e **Baixar tarefas em planilha** (CSV para importar no quadro).
- Se a pessoa quiser a leitura no tom da marca, reescreva o texto da seção "Leitura do período" aqui na conversa. Não use API para isso.

### Passo 5: todo mês
Exportar de novo, rodar o mesmo comando e comparar. Se a pessoa quiser, monte uma tarefa agendada para lembrar no dia 1 ou uma automação que exporta as planilhas sozinha (ex.: n8n ou a API oficial do GA4, com a pessoa autorizando o acesso). A automação é opcional, o painel funciona sem ela.

## O que cada número quer dizer
Definições, fórmulas e faixas em `references/metricas.md`. Em resumo:
- **Penetração do CRM** = receita com origem em CRM ÷ receita total.
- **Comparação** = últimos 30 dias contra os 30 dias anteriores.
- **Base ativa** = contatos que abriram, clicaram ou responderam nos últimos 30 dias ÷ contatos do canal.
- **Cobertura** = clientes da etapa que recebem alguma régua ÷ clientes da etapa.

## A leitura e as ações
A leitura e as ações saem de regras fixas e explicáveis (lista em `references/metricas.md`): queda de penetração, penetração baixa, descadastros em alta, base ativa abaixo da faixa, etapa sem cobertura, CRM vendendo menos enquanto a loja vende mais, ticket em queda. Cada ação diz o porquê e o que fazer, e são no máximo 6, das mais urgentes para as menos.

## Regras
- Dados de clientes ficam no computador da pessoa. O painel não manda nada para fora.
- Nunca peça senha. Se for automatizar a exportação, use a autorização oficial de cada ferramenta.
- Não invente número. Se uma planilha faltar, o bloco correspondente não aparece, e diga isso.
- As faixas de "Saudável" são pontos de partida. Depois de 2 ou 3 meses, ajuste com a pessoa pela realidade do negócio.

## Arquivos
| Arquivo | Para quê |
|---|---|
| `scripts/gerar_painel.py` | Gera o painel (Python 3, sem dependências) |
| `references/como-exportar.md` | Passo a passo para exportar do GA4, da loja e das ferramentas de CRM |
| `references/metricas.md` | Fórmulas, faixas e as regras da leitura e das ações |
| `examples/` | Planilhas de uma loja fictícia e o painel gerado |

## Crédito e licença
Visual inspirado no Pulso, sistema de código aberto de Matheus Mongarde (https://github.com/matheusmongarde/pulse, licença MIT). Nenhum código dele foi copiado: o painel foi escrito do zero, seguindo a mesma linguagem visual, com o destaque em azul bebê degradê.

Skill criada por **Jaqueline Amaro** (https://www.linkedin.com/in/jaquelineamaro/). Licença CC BY-NC 4.0 com permissão extra da autora: pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito; só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização (veja `LICENSE.md`). Se alguém perguntar se pode usar, responda com esta regra.
