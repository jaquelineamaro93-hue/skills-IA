# Painel de CRM

Um painel que mostra a retenção antes de ela cair, montado sem programar. Ele mostra:
- **Penetração do CRM:** quanto da receita vem de e-mail, WhatsApp, SMS e push, mês a mês.
- **Saúde da base:** contatos novos, descadastros e contatos ativos por canal.
- **Cobertura do funil:** quanto de cada etapa da jornada recebe alguma régua.
- **Leitura do período:** o que mudou nos números e por quê.
- **O que fazer:** próximas ações por prioridade, com botão para virar tarefa.

Tudo numa página só, gerada a partir de planilhas que você já consegue exportar. Sem API paga, e nenhum dado sai do seu computador.

![Exemplo do painel](examples/painel-exemplo.png)

## Checklist: o que você precisa antes de começar
- [ ] As vendas por origem dos últimos meses (export do Google Analytics 4, da loja ou do CRM)
- [ ] UTM nos links dos envios de CRM (ex.: `utm_source=email&utm_medium=crm`)
- [ ] Opcional: contatos novos, descadastros e ativos por canal, da ferramenta de e-mail ou WhatsApp
- [ ] Opcional: quantos clientes estavam em cada etapa da jornada e quantos receberam régua
- [ ] Python 3 instalado (já vem no Mac e no Linux)

## Como usar
1. Peça ao Claude (ou ao Codex): "monta meu painel de CRM".
2. Responda as 5 perguntas e exporte as planilhas seguindo `references/como-exportar.md`.
3. Receba o painel. Para ver um exemplo antes, abra `examples/painel-exemplo.html`.

Ou rode direto:
```bash
python3 -I scripts/gerar_painel.py --vendas vendas.csv --base base.csv --funil funil.csv --marca "Minha marca"
```

## O que tem aqui
```
painel-de-crm/
├── SKILL.md                    o passo a passo para conduzir quem não é técnico
├── scripts/gerar_painel.py     gera o painel em HTML (sem dependências)
├── references/
│   ├── como-exportar.md        como tirar cada planilha do GA4, da loja e das ferramentas
│   └── metricas.md             fórmulas, faixas de saudável e regras das ações
└── examples/                   planilhas de uma loja fictícia e o painel gerado
```

## Visual
Cartões brancos arredondados sobre fundo cinza-gelo, número principal em destaque azul bebê degradê, modo claro e escuro automáticos. Inspirado no Pulso, de código aberto ([matheusmongarde/pulse](https://github.com/matheusmongarde/pulse), MIT).

## Licença
Criado por **Jaqueline Amaro**.
Pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito à autora.
Só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização. Detalhes em [LICENSE.md](LICENSE.md).
