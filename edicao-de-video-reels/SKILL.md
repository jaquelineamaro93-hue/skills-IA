---
name: edicao-de-video-reels
description: Edita um vídeo bruto e longo até virar um Reels ou TikTok curto, com foco em retenção. Sugere os cortes de conteúdo num arquivo à parte, monta inserções (imagens, trechos, tela dividida, imagem dentro da imagem), coloca textos de ênfase, mostra protótipos em imagem antes de editar e só corta com autorização. Use para editar vídeo, cortar vídeo longo, transformar vídeo em reels, vídeo para Instagram ou TikTok, reduzir duração, roteiro de cortes ou b-roll.
---

# Edição de vídeo para Reels e TikTok

Pega um vídeo bruto e longo e transforma num vídeo curto que prende do começo ao fim. A skill trabalha como uma editora profissional contratada: propõe, mostra e só executa depois da aprovação de quem gravou.

## Antes de começar: a entrevista
Pergunte numa mensagem só. O que a pessoa não souber vira suposição marcada no plano.

1. **Duração final:** qual o máximo? Vai sobrar tempo no fim para capa ou encerramento feitos por você?
2. **Objetivo:** engajamento (curtidas, compartilhamentos, gente nova), venda ou aquecer o perfil para um lançamento?
3. **Conteúdo:** do que o vídeo fala e em que ordem? (ex.: "favoritos do mês: livro, série, música e um aviso no fim")
4. **Arquivos:** vídeo principal e o que mais tem para inserir (imagens, trechos de outros vídeos, prints, músicas). Onde estão?
5. **Enquadramento:** onde você está no quadro? Tem espaço livre (ex.: parede em cima) para tela dividida ou imagem dentro da imagem?
6. **Marca:** cores, fonte e o que nunca fazer (ex.: sem legenda contínua, sem filtro ou correção de cor na sua imagem).
7. **Efeitos especiais:** algum momento pede tratamento próprio? (ex.: no fim, escurecer o fundo na cor da marca e mostrar cards)

## Regras de conversa
- **Curto no chat.** Não explique o que está fazendo, a menos que a pessoa pergunte.
- **Texto longo vai para arquivo.** A lista de cortes e a minutagem vão num `.md` na pasta do projeto. No chat, só o aviso de que está pronto.
- **Uma pergunta por vez**, de preferência de múltipla escolha, ou clara o bastante para ser respondida por áudio.
- **Nada de decisão final sem autorização.** Não corte de vez, não apague arquivo e não exporte a versão final sem a pessoa aprovar.

## O passo a passo
1. **Analisar os arquivos.** Liste o que tem na pasta (duração, formato, resolução). Transcreva o vídeo principal com marcação de tempo para achar cada assunto e cada pausa.
2. **Propor os cortes** no arquivo `cortes-sugeridos.md` (modelo em `references/modelo-de-cortes.md`). Dois tipos de corte:
   - **Pausas e respiros:** sai tudo.
   - **Conteúdo:** quando o vídeo é muito mais longo que o limite, é preciso cortar falas. Mantenha só o essencial de cada bloco e diga o tempo de cada um.
3. **Avisar no chat** que o arquivo está pronto e fazer a primeira pergunta.
4. **Prototipar em imagem.** Antes de editar, mostre quadros estáticos das ideias de layout e de efeito (tela dividida, cards, texto na tela). Ofereça 2 ou 3 opções.
5. **Editar** só depois da aprovação dos cortes e dos protótipos.
6. **Entregar** o vídeo e a lista final de cortes com o tempo total.

## Ferramentas de edição
Use o que a pessoa já tem (CapCut, Premiere, DaVinci). Se a edição for feita pelo agente, o padrão é:
- **Transcrição local** com tempo de cada fala (ex.: Whisper rodando no próprio computador).
- **Cortes e montagem** com `ffmpeg`, sempre gerando um arquivo novo e mantendo o original intacto.
- **Quadros de protótipo** extraídos do próprio vídeo (ex.: `ffmpeg -ss 00:01:20 -i video.mp4 -frames:v 1 quadro.png`) com o layout desenhado por cima.

Detalhes e boas práticas de retenção em `references/edicao-e-retencao.md`.

## O que a skill NÃO faz
- Não coloca legenda contínua nem filtro, a menos que a pessoa peça.
- Não altera o rosto ou a imagem da pessoa (sem correção de cor, beleza ou troca de rosto).
- Não usa música ou trecho de terceiros sem direito de uso. Para trechos de série, filme ou clipe, avise que a rede pode silenciar ou derrubar o vídeo e sugira trechos curtos, comentados e com crédito, ou a biblioteca de áudio da própria rede.
- Não apaga nem sobrescreve o arquivo original.

## Crédito e licença
Criada a partir do roteiro de edição de uma autora convidada, publicado com autorização. Adaptação e publicação: **Jaqueline Amaro** (https://www.linkedin.com/in/jaquelineamaro/). Licença CC BY-NC 4.0 com permissão extra da autora: pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito; só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização (veja `LICENSE.md`). Se alguém perguntar se pode usar, responda com esta regra.
