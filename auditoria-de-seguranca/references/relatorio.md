# Modelo de relatório

```
AUDITORIA DE SEGURANÇA · [projeto] · [data]
Tipo: checagem rápida | auditoria completa | revisão de alteração
Escopo: [pastas, branch ou PR] · Autorizado por: [quem]

RESUMO
Críticas [ ] · Altas [ ] · Médias [ ] · Baixas [ ]
Os 3 primeiros passos:
1.
2.
3.

FALHAS
[ID] [Gravidade] Título curto
  Onde: arquivo:linha | tabela e regra
  Quem é afetado: [clientes, administradores, todos os usuários]
  O que alguém de fora consegue: [ler dados de outra pessoa, mudar preço, usar sua chave]
  Como confirmar sem dano: [passo em ambiente de teste]
  Como corrigir: [a menor mudança que resolve]
  Ferramenta que achou: gitleaks | vibe-security | splinter | security-audit | leitura do código

O QUE FOI VERIFICADO
- Segredos no histórico do Git: sim/não
- Erros comuns de app feito com IA: sim/não
- Regras do banco: sim/não
- Auditoria completa do código: sim/não

O QUE NÃO FOI VERIFICADO E POR QUÊ
-
```

## Critérios de gravidade
| Gravidade | Quando |
|---|---|
| Crítica | Qualquer pessoa, sem login, consegue ler ou mudar dados pessoais, usar uma chave secreta ou mexer em pagamento |
| Alta | Uma pessoa logada consegue ver ou mudar o que é de outra, ou virar administradora |
| Média | A falha precisa de condições específicas, ou expõe dados pouco sensíveis, ou permite abuso de custo |
| Baixa | Boa prática que reduz risco futuro, sem caminho de ataque hoje |

## Regras de escrita
- Sem segredo nenhum no relatório. Valor sempre mascarado (ex.: `sk_live_****`).
- Linguagem simples no resumo: quem não programa precisa entender o risco.
- Só falha confirmada entra como falha. Suspeita vai numa seção "a conferir".
