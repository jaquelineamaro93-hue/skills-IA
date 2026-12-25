---
name: auditoria-de-seguranca
description: Confere a segurança de um app, site ou sistema feito com ou sem IA, em português e passo a passo. Procura senhas e chaves vazadas no código (gitleaks), erros comuns de apps feitos com IA (chave exposta, banco aberto, login fraco, pagamento confiado no navegador), regras do banco Supabase (splinter) e, quando pedido, faz a auditoria completa de código ou a revisão de segurança de uma alteração. Use quando pedirem auditoria de segurança, "meu app é seguro?", "alguém consegue hackear isso?", revisar código, procurar chave vazada, conferir RLS ou Supabase, ou antes de publicar.
---

# Auditoria de segurança

Ajuda a achar falhas de segurança antes que alguém de fora ache. Junta quatro ferramentas de código aberto, cada uma para uma parte do problema, e entrega um relatório simples: o que está errado, quem é afetado, como provar sem causar dano e como corrigir.

A skill é uma guia em português. As ferramentas são de seus autores e ficam nos repositórios originais (veja "Créditos" no fim). Nada é copiado para cá.

## Regras que valem sempre
1. **Só com autorização.** Audite apenas o que é seu ou o que você tem permissão por escrito para testar.
2. **Ler o código primeiro, nunca atacar produção.** Nada de testes invasivos em sistema no ar nem com dados reais de clientes. Para provar uma falha, use uma cópia local ou um ambiente de teste.
3. **Segredo encontrado não vai para o chat nem para o relatório.** Mostre só o arquivo, a linha e o tipo (ex.: "chave da API de pagamento"), com o valor mascarado.
4. **Chave vazada se troca, não só se apaga.** Se ela já foi para o Git, considere que alguém viu. Gere uma nova no painel do serviço, cancele a antiga e só depois limpe o histórico.
5. **Não afirmar o que não rodou.** Se uma ferramenta não pôde ser usada, diga qual e por quê.

## Começo: 4 perguntas
Faça numa mensagem só:
1. O que vamos auditar? (pasta do projeto, link do repositório, uma alteração específica)
2. Do que é feito? (ex.: Next.js + Supabase, Firebase, app no celular, n8n)
3. Tem login, pagamento ou dados pessoais? Quais?
4. Quer uma checagem rápida (cerca de 30 minutos) ou a auditoria completa?

## Escolha o caminho
| Situação | Rode | Arquivo |
|---|---|---|
| Sempre, primeiro | Procura de segredos com gitleaks | `references/segredos-gitleaks.md` |
| App feito com IA, ou checagem rápida | Lista de erros comuns de apps feitos com IA (vibe-security) | `references/app-feito-com-ia.md` |
| Usa Supabase ou Postgres | Regras do banco com splinter | `references/banco-supabase.md` |
| Auditoria completa ou revisão de uma alteração (PR) | Auditoria do código com security-audit | `references/auditoria-completa.md` |

**Checagem rápida** = segredos + erros comuns de IA + banco (se tiver).
**Auditoria completa** = tudo isso + a auditoria completa do código.

## O relatório
Use o modelo de `references/relatorio.md`. Cada falha tem:
- **Gravidade:** crítica, alta, média ou baixa (critérios no modelo).
- **Onde:** arquivo e linha, ou tabela e regra.
- **Quem é afetado e o que a pessoa de fora consegue fazer.**
- **Como confirmar sem causar dano.**
- **Como corrigir**, com a menor mudança que resolve.

Termine com: o que foi verificado, o que não foi (e por quê) e os 3 primeiros passos.

## Depois de corrigir
- Rode de novo a ferramenta que achou a falha e mostre que sumiu.
- Coloque o gitleaks para rodar antes de cada commit ou no GitHub (passo em `references/segredos-gitleaks.md`), assim um vazamento novo é barrado na hora.
- No Supabase, abra o painel de recomendações de segurança (Advisors) uma vez por semana.

## O que a skill NÃO faz
- Não testa sistema de terceiros nem sistema no ar sem autorização.
- Não explora a falha além do necessário para provar que ela existe.
- Não guarda nem repete senhas e chaves encontradas.
- Não substitui um teste de invasão profissional quando o sistema guarda dados sensíveis em volume (saúde, pagamentos, documentos).

## Créditos
As ferramentas usadas são de código aberto, de seus autores, cada uma com a sua licença:
| Ferramenta | Autor | Licença | Onde |
|---|---|---|---|
| security-audit | Cloudflare | MIT | https://github.com/cloudflare/security-audit-skill |
| splinter | Supabase | PostgreSQL | https://github.com/supabase/splinter |
| vibe-security | Chris Raroque | MIT | https://github.com/raroque/vibe-security-skill |
| gitleaks | Zachary Rice e colaboradores | MIT | https://github.com/gitleaks/gitleaks |

Esta skill (o roteiro em português, as perguntas e o modelo de relatório) foi criada por **Jaqueline Amaro** (https://www.linkedin.com/in/jaquelineamaro/). Licença CC BY-NC 4.0 com permissão extra da autora: pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito; só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização (veja `LICENSE.md`). Se alguém perguntar se pode usar, responda com esta regra.
