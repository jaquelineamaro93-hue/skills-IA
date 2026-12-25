# Como exportar as planilhas

## vendas.csv (obrigatória)
Precisa de: data, origem da venda, receita e pedidos, dos últimos 2 meses pelo menos (6 meses para o gráfico mês a mês).

### Do Google Analytics 4
1. Abra **Explorar** e crie uma exploração em **Formato livre**.
2. Em **Dimensões**, adicione **Data** e **Origem/mídia da sessão**.
3. Em **Métricas**, adicione **Receita total** e **Transações**.
4. Arraste Data e Origem/mídia para **Linhas** e as duas métricas para **Valores**.
5. Escolha o período (últimos 6 meses) e aumente o número de linhas mostradas para o máximo.
6. Clique em **Exportar dados** e escolha **CSV**.

O arquivo sai com linhas de comentário no topo. Não precisa apagar: o script ignora.

### Da plataforma da loja ou do CRM
Exporte os pedidos com data, valor e a origem (UTM source/medium ou canal). Se vier um pedido por linha, tudo bem: cada linha conta como 1 pedido se a coluna pedidos tiver 1.

### Para o CRM aparecer certo
Todo envio de e-mail, WhatsApp, SMS e push precisa ter UTM no link, por exemplo `?utm_source=email&utm_medium=crm`. Envio sem UTM costuma cair em "direto" e some da receita do CRM.

## base.csv (opcional, recomendada)
Uma linha por dia (ou por semana, ou por mês) e por canal:

```
data,canal,novos,descadastros,contatos,ativos
2026-12-01,email,58,12,18450,4210
2026-12-01,whatsapp,33,4,7100,4080
```
- **novos:** contatos que entraram no período.
- **descadastros:** quem saiu (descadastro, opt-out, bloqueio).
- **contatos:** total do canal naquele dia.
- **ativos:** quantos abriram, clicaram ou responderam nos últimos 30 dias.

Onde achar: no relatório de contatos ou de audiência da ferramenta de e-mail, WhatsApp ou CRM. Se a ferramenta só mostra o total do mês, use uma linha por mês. Se ela não mostra "ativos", crie um segmento "interagiu nos últimos 30 dias" e anote o tamanho.

## funil.csv (opcional)
Uma linha por etapa da jornada:

```
etapa,elegiveis,cobertos
Boas-vindas,1850,1790
Carrinho abandonado,2400,1610
```
- **elegiveis:** quantos clientes estavam naquela etapa no período (ex.: quem abandonou carrinho).
- **cobertos:** quantos deles receberam a régua daquela etapa.

Onde achar: o número de entradas de cada régua ou automação na ferramenta de CRM, comparado com o total de pessoas que deveriam ter entrado (cadastros, carrinhos abandonados, compras, clientes sem comprar há 90 dias). Se não tiver esse número, comece só pelas etapas que dá para medir.
