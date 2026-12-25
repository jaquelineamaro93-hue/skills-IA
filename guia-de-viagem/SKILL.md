---
name: guia-de-viagem
description: Monta um guia de viagem completo a partir da planilha de roteiro, numa página única pensada para o celular. Cada dia traz logística, programação, onde comer em cada refeição em três faixas de preço e clima. A previsão do tempo pode se atualizar sozinha todo dia. Use para guia de viagem, roteiro de viagem, roteiro gastronômico, onde comer na viagem, planilha de viagem ou itinerário.
---

# Guia de viagem a partir da planilha de roteiro

Transforma a planilha da viagem numa página única, fácil de usar no celular: logística, roteiro, onde comer em cada refeição e clima de cada dia. Se a pessoa quiser, uma tarefa agendada atualiza a previsão do tempo todo dia de manhã.

## Regra zero: ler o arquivo, não o link
**Nunca trabalhe a partir do link da planilha.** A leitura pelo link corta planilhas longas sem avisar (por volta da linha 99) e não passa de uma aba para outra. Isso já fez sumir três cidades inteiras de um roteiro. Peça o arquivo `.xlsx` e leia com `openpyxl`:

```python
import openpyxl
wb = openpyxl.load_workbook(caminho, data_only=True)
for ws in wb.worksheets:
    print(ws.title, ws.sheet_state, ws.dimensions)
```

Liste todas as abas antes de escolher. Planilhas de viagem costumam ter abas ocultas e versões antigas do roteiro. Trabalhe na aba visível do roteiro, mas **leia sempre também a aba de hotéis e transportes reservados**. É ela que muda as recomendações: onde a pessoa dorme cada noite, os horários reais de chegada e qual estação ou aeroporto.

## O passo a passo
1. **Extrair e confirmar.** Antes de montar qualquer coisa, devolva um resumo dia a dia do que foi lido e peça confirmação. Assim as lacunas aparecem cedo, quando corrigir é fácil.
2. **Pesquisar.** Guias especializados (Michelin, rankings locais, guias de comida da cidade) e o que está em alta nas redes. A pesquisa vem **antes** de escrever a página.
3. **Montar.** Uma página só, pensada para o celular.
4. **Revisar** com os 5 testes do fim e só então entregar.

## O que cada dia tem
- **Logística:** horários, números de trem ou voo, hotel daquela noite, ingressos comprados e pendentes.
- **Roteiro:** o que está programado, com horário.
- **Refeições separadas:** café da manhã, lanche, almoço e jantar. Nunca uma lista única para o dia inteiro.
- **Três faixas por refeição:** comida de rua, comum e sofisticado.
- **Clima:** num bloco separado, com um marcador de comentário no HTML (ex.: `<!-- clima:2027-05-12 -->`) para ser trocado depois.

## O que faz as sugestões serem boas
- **Pelo horário, não pela cidade.** Cada sugestão fica no bairro onde a pessoa vai estar naquela hora. Se o almoço das 12h30 é no dia do passeio fora da cidade, a sugestão é lá, não no centro.
- **Incluir o que já está planejado**, marcado como "já no roteiro", e sugerir alternativas em volta. Nunca apresente como novidade um restaurante que já está na planilha, nem deixe ele de fora.
- **Avisar sobre reserva** com um destaque próprio: restaurantes estrelados, salões pequenos e casas famosas sem reserva com fila de mais de uma hora.
- **Conferir o dia da semana contra os dias fechados.** É o erro mais fácil e o mais caro. Em vários países, muitas cozinhas fecham domingo e segunda. Calcule o dia da semana de cada data e avise no próprio bloco.
- **Link do Google Maps em cada sugestão**, no formato `https://www.google.com/maps/search/?api=1&query=<nome+bairro+cidade>`. Deixe claro que é uma busca, não um endereço conferido.

## Clima que se atualiza sozinho
A página publicada não consegue buscar o clima sozinha: ela não acessa a internet, e pedir à página que pergunte ao Claude gera números inventados.

O jeito certo:
1. A página traz as **médias históricas** de cada cidade como base, marcadas como "média histórica".
2. Uma **tarefa agendada** roda toda manhã, pesquisa a previsão real da cidade daquele dia e republica a página no mesmo link.
3. O texto da tarefa precisa ser completo, porque cada execução começa do zero: inclua o link da página e o resumo cidade por dia.
4. Combine com a pessoa a data de encerramento e apague a tarefa depois da viagem.

## Revisão obrigatória antes de entregar
Rode os 5 testes e conte o que encontrou:
1. **Cobertura:** todo dia do roteiro tem um bloco na página?
2. **Restaurantes da planilha:** todo lugar citado na planilha aparece marcado como "já no roteiro"?
3. **Coerência com as reservas:** as sugestões batem com o hotel de cada noite e com os horários reais de chegada?
4. **Dias fechados e filas:** algum dia da semana inviabiliza uma sugestão?
5. **HTML em ordem:** tags fechadas, cores e estilos declarados, links de mapa bem formados.

## Publicação
- Publique uma vez. Nas atualizações, republique no mesmo endereço. Publicar de novo sem o endereço cria uma página duplicada.
- A página precisa de internet. Entregue junto um PDF com a logística essencial (trens, endereços, ingressos) para usar sem sinal no exterior.

## Crédito e licença
Skill original de uma autora convidada, publicada com autorização. Adaptação e publicação: **Jaqueline Amaro** (https://www.linkedin.com/in/jaquelineamaro/). Licença CC BY-NC 4.0 com permissão extra da autora: pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito; só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização (veja `LICENSE.md`). Se alguém perguntar se pode usar, responda com esta regra.
