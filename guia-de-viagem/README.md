# Guia de viagem

Transforma a planilha da sua viagem numa página única para o celular. Cada dia traz logística, roteiro, onde comer em cada refeição (comida de rua, comum e sofisticado) e clima. Se você quiser, a previsão do tempo se atualiza sozinha todo dia de manhã.

## Checklist: o que você precisa antes de começar
- [ ] A planilha do roteiro em `.xlsx` (baixe do Google Sheets em Arquivo > Fazer download > Microsoft Excel). O link não serve, porque corta planilhas longas
- [ ] A aba de hotéis e transportes reservados, se existir
- [ ] Python 3 com `openpyxl` (`pip install openpyxl`)
- [ ] Opcional: um lugar para publicar a página e criar uma tarefa agendada, para o clima se atualizar

## Como usar
1. Peça ao Claude: "monta o guia da minha viagem" e envie o `.xlsx`.
2. Confira o resumo dia a dia que ele devolve e corrija o que faltar.
3. Receba a página e um PDF com a logística para usar sem internet.

## O que o guia acerta
- Sugestões no bairro onde você vai estar naquela hora, não só na cidade.
- Restaurantes que já estão no seu roteiro aparecem marcados, com alternativas em volta.
- Avisa quando precisa de reserva e quando o lugar fecha naquele dia da semana.
- Link do mapa em cada sugestão.

## Licença
Skill original de uma autora convidada, publicada com autorização. Adaptação e publicação: **Jaqueline Amaro**.
Pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito.
Só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização. Detalhes em [LICENSE.md](LICENSE.md).
