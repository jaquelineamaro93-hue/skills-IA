# Edição e retenção

## O que prende quem assiste
- **Gancho nos 3 primeiros segundos:** a frase mais forte, um resultado ou uma pergunta. Nada de "oi, gente".
- **Ritmo:** troque algo na tela a cada 2 a 4 segundos (corte, zoom leve, inserção, texto).
- **Sem pausas:** respiros e silêncios saem. Deixe um respiro só quando ele faz parte da graça.
- **Texto de ênfase, não legenda:** 1 a 4 palavras nas ideias principais, na fonte e cor da marca, fora da área do rosto e longe das bordas onde a rede coloca botões.
- **Fim que puxa ação:** pergunta para comentar, convite para salvar ou o aviso do próximo passo.

## Layouts com espaço livre no quadro
| Layout | Quando usar |
|---|---|
| Tela dividida (metade de cima com a inserção, metade de baixo com a pessoa) | Mostrar capa, produto ou trecho enquanto a pessoa fala |
| Imagem dentro da imagem (janela pequena no espaço livre) | Inserção curta, sem tirar a atenção do rosto |
| Inserção em tela cheia (b-roll) | 1 a 2 segundos, para quebrar o ritmo |
| Fundo escurecido com cards | Avisos e chamadas no fim (newsletter, link, lançamento) |

Nunca corte o rosto da pessoa para caber a inserção.

## Efeito de fundo escurecido com cards (exemplo)
1. Camada de cor da marca por cima da imagem, com 40% a 60% de transparência.
2. Cards com os títulos que a pessoa cita, entrando um por vez, no ritmo da fala.
3. Mostre 2 ou 3 versões em imagem estática antes de editar.

## Comandos úteis de ffmpeg
Sempre gerar arquivo novo.

Cortar um trecho sem perder qualidade:
```bash
ffmpeg -ss 00:00:41 -to 00:01:05 -i bruto.mp4 -c copy trecho-01.mp4
```
Juntar trechos (lista num arquivo `trechos.txt`, uma linha `file 'trecho-01.mp4'` por trecho):
```bash
ffmpeg -f concat -safe 0 -i trechos.txt -c copy montado.mp4
```
Achar silêncios (para remover pausas):
```bash
ffmpeg -i bruto.mp4 -af silencedetect=noise=-35dB:d=0.4 -f null - 2>&1 | grep silence_
```
Tirar um quadro para protótipo:
```bash
ffmpeg -ss 00:01:20 -i bruto.mp4 -frames:v 1 quadro.png
```

## Formato de entrega
Vertical 1080x1920, 30 quadros por segundo, H.264, áudio AAC. Confira a duração final contra a meta antes de entregar.
