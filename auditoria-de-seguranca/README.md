# Auditoria de segurança

Confere se o seu app, site ou sistema está seguro antes que alguém de fora descubra o contrário. Procura chaves vazadas, os erros mais comuns de apps feitos com IA e as regras do banco Supabase. Se você pedir, faz também a auditoria completa do código ou revisa uma alteração antes de publicar.

É um roteiro em português que usa quatro ferramentas de código aberto, cada uma de seus autores: gitleaks, vibe-security, splinter e security-audit, da Cloudflare. Os links estão em "Créditos", no fim.

## Checklist: o que você precisa antes de começar
- [ ] O código do projeto na sua máquina ou o link do repositório, e autorização para auditar
- [ ] Saber do que o app é feito (ex.: Next.js + Supabase) e se tem login, pagamento ou dados pessoais
- [ ] gitleaks instalado (`brew install gitleaks`, Docker ou o programa pronto)
- [ ] Node.js, para instalar a vibe-security e a auditoria completa
- [ ] Se usa Supabase: acesso ao painel do projeto ou ao editor de SQL

Não precisa de API paga.

## Como usar
1. Peça ao Claude (ou ao Codex): "faz uma auditoria de segurança do meu app".
2. Responda as 4 perguntas e escolha entre a checagem rápida e a auditoria completa.
3. Receba o relatório com as falhas por gravidade, como confirmar cada uma sem causar dano e como corrigir.

## Checagem rápida ou completa?
| | Checagem rápida | Auditoria completa |
|---|---|---|
| Tempo | Cerca de 30 minutos | Horas |
| O que roda | Segredos, erros comuns de IA, banco | Tudo isso + leitura completa do código |
| Para quando | Todo app antes de publicar, e de vez em quando | Antes de um lançamento grande ou com dados sensíveis |

## O que tem aqui
```
auditoria-de-seguranca/
├── SKILL.md                        o roteiro, as regras e os créditos
└── references/
    ├── segredos-gitleaks.md        procurar chaves vazadas e barrar vazamentos novos
    ├── app-feito-com-ia.md         checagem rápida dos erros comuns de apps feitos com IA
    ├── banco-supabase.md           regras do banco com splinter ou com o painel do Supabase
    ├── auditoria-completa.md       auditoria completa e revisão de alteração (Cloudflare)
    └── relatorio.md                modelo de relatório e critérios de gravidade
```

## Regras
Só audita o que você tem autorização para testar. Lê o código, não ataca sistema no ar. Não mostra nem guarda as chaves que encontrar. E, se achar uma chave vazada, o primeiro passo é trocar a chave, não só apagar do código.

## Créditos
| Ferramenta | Autor | Licença |
|---|---|---|
| [security-audit](https://github.com/cloudflare/security-audit-skill) | Cloudflare | MIT |
| [splinter](https://github.com/supabase/splinter) | Supabase | PostgreSQL |
| [vibe-security](https://github.com/raroque/vibe-security-skill) | Chris Raroque | MIT |
| [gitleaks](https://github.com/gitleaks/gitleaks) | Zachary Rice e colaboradores | MIT |

## Licença
Criado por **Jaqueline Amaro**. A licença vale para o roteiro em português, não para as ferramentas, que seguem as licenças de seus autores.
Pode usar de graça no seu negócio, nos seus projetos (inclusive comerciais) e com seus clientes, com crédito à autora.
Só não pode vender a skill, cobrar acesso a ela ou colocá-la dentro de curso ou produto pago sem autorização. Detalhes em [LICENSE.md](LICENSE.md).
