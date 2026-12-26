# Edição de vídeo para Reels e TikTok

Transforma um vídeo bruto e longo num Reels ou TikTok curto que prende do começo ao fim. A skill sugere os cortes num arquivo à parte, mostra protótipos em imagem e só edita depois que você aprova.

## Checklist: o que você precisa antes de começar
- [ ] O vídeo bruto e os arquivos para inserir (imagens, trechos, músicas com direito de uso) numa pasta só
- [ ] A duração máxima e o objetivo do vídeo (engajamento, venda, aquecer o perfil)
- [ ] O que nunca fazer (ex.: sem legenda contínua, sem filtro na sua imagem)
- [ ] Para o agente editar: `ffmpeg` instalado e, se quiser transcrição, o Whisper rodando no seu computador. Ou edite por conta própria no CapCut, Premiere ou DaVinci seguindo a lista de cortes

## Como usar
1. Peça ao Claude: "edita meu vídeo para reels" e diga a pasta dos arquivos.
2. Responda a entrevista.
3. Leia o `cortes-sugeridos.md`, responda as perguntas (uma por vez) e escolha o protótipo.
4. Aprove e receba o vídeo editado.

## O que tem aqui
```
edicao-de-video-reels/
├── SKILL.md                      a entrevista, as regras de conversa e o passo a passo
└── references/
    ├── modelo-de-cortes.md       o arquivo de cortes sugeridos
    └── edicao-e-retencao.md      retenção, layouts, efeitos e comandos de ffmpeg
```

## Licença
Criada a partir do roteiro de edição de uma autora convidada, publicado com autorização. Adaptação e publicação: **Jaqueline Amaro**.
Pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito.
Só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização. Detalhes em [LICENSE.md](LICENSE.md).
