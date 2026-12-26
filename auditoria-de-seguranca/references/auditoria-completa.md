# Auditoria completa do código (security-audit, da Cloudflare)

Para quando pedirem uma auditoria completa, um teste de invasão do código ou a revisão de segurança de uma alteração (PR). A skill da Cloudflare lê o código primeiro, separa o sistema em partes, procura falhas que quebram uma fronteira de confiança de verdade e só confirma uma falha com prova.

Original: https://github.com/cloudflare/security-audit-skill (MIT).

## Instalar no Claude Code
```bash
git clone https://github.com/cloudflare/security-audit-skill.git ~/src/security-audit-skill
```
```bash
mkdir -p ~/.claude/skills && rm -rf ~/.claude/skills/security-audit && cp -rL ~/src/security-audit-skill/skills/security-audit ~/.claude/skills/security-audit
```
Copie, não faça link: se a skill mudar no meio da auditoria, ela mistura versões. Precisa de Node 18 ou mais novo e do git. Para o Codex, a pasta é `~/.codex/skills/`.

Para atualizar: `git pull` na pasta clonada e copie de novo.

## Usar
Abra o agente **fora** da pasta que vai ser auditada, informe o caminho e peça:
```
faça uma auditoria de segurança deste código: <caminho>
```
Para uma alteração só:
```
revise a segurança desta alteração (branch ou PR <número>)
```
Na auditoria completa, a skill primeiro mostra um plano com a estimativa de tempo, o que ela não vai conseguir ver e perguntas para você. Leia e responda antes de deixar seguir.

## Quanto custa
A auditoria completa usa vários agentes e pode levar horas, consumindo bastante do seu plano. Para a maioria dos apps pequenos, comece pela checagem rápida (segredos, erros comuns de IA e banco). Deixe a completa para antes de um lançamento grande ou quando o sistema guarda dados sensíveis.

## O que trazer para o relatório
Use as falhas confirmadas pela skill (não as suspeitas) no modelo de `references/relatorio.md`, mantendo a prova e a correção sugerida. Traduza para linguagem simples o "quem é afetado" e o "o que a pessoa de fora consegue fazer".
