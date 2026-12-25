# Métricas, faixas e regras

## Período
- **Atual:** os 30 dias que terminam na data mais recente da planilha de vendas.
- **Anterior:** os 30 dias antes desse período.
- **Mês a mês:** os últimos 6 meses do calendário. O mês em andamento aparece com `*`.

## Números do topo
| Número | Conta |
|---|---|
| Receita | soma da receita no período |
| Pedidos | soma dos pedidos |
| Ticket médio | receita ÷ pedidos |
| Receita do CRM | receita das linhas cuja origem tem uma palavra de CRM (e-mail, WhatsApp, SMS, push, crm ou as que você configurar) |
| Penetração do CRM | receita do CRM ÷ receita total |
| Pedidos do CRM | pedidos dessas mesmas linhas |

A variação compara com os 30 dias anteriores. Seta e cor seguem o que é bom: para descadastros, subir é ruim.

## Base
- **Saldo** = novos − descadastros.
- **% ativos** = ativos ÷ contatos, na data mais recente de cada canal.

| Canal | Saudável a partir de | Atenção a partir de |
|---|---|---|
| E-mail | 20% | 10% |
| WhatsApp | 40% | 20% |
| SMS | 10% | 5% |
| Push | 10% | 5% |
| Outros | 20% | 10% |

Abaixo de "Atenção" é "Crítico". São pontos de partida para começar a medir, não regra de mercado. Ajuste com `--faixas` depois de 2 ou 3 meses de histórico.

## Cobertura do funil
- **Cobertura** = cobertos ÷ elegíveis.
- Saudável a partir de 80%, Atenção a partir de 50%, abaixo disso Crítico.

## Regras das ações
| Quando | Prioridade | Ação |
|---|---|---|
| Penetração caiu 10% ou mais | Alta | Recuperar a receita do CRM |
| Penetração abaixo da referência (padrão 10%) | Alta | Montar as réguas básicas |
| Descadastros subiram 20% ou mais | Alta se o saldo ficou negativo, senão Média | Revisar frequência e segmentação |
| Base ativa de um canal em Atenção ou Crítico | Média ou Alta | Reativar a base do canal |
| Etapa do funil em Atenção ou Crítico | Média ou Alta | Cobrir a etapa |
| Loja vendeu mais e o CRM vendeu menos pedidos | Média | Entender por que o CRM vendeu menos (UTM, régua parada) |
| Ticket médio caiu 5% ou mais | Baixa | Subir o ticket médio |
| Nada disso | Baixa | Manter e testar |

No máximo 6 ações, das mais urgentes para as menos.

## Selo da leitura
- **Saudável:** nenhuma ação Alta.
- **Atenção:** uma ação Alta.
- **Crítico:** duas ou mais ações Altas.

## Limites
- A receita do CRM depende da UTM nos envios e da atribuição da ferramenta de análise. Serve para ver tendência, não para fechar contas de comissão.
- Venda que passou por mais de um canal fica com a origem que a ferramenta atribuiu.
