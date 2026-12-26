# Erros comuns em apps feitos com IA (vibe-security)

Quem cria app rápido com IA costuma cair nas mesmas falhas. A skill vibe-security, de Chris Raroque, tem a lista completa e os exemplos. Instale e rode junto com esta.

Original: https://github.com/raroque/vibe-security-skill (MIT).

## Instalar no Claude Code
```bash
npx skills add https://github.com/raroque/vibe-security-skill --skill vibe-security
```
Precisa do Node.js. Depois, numa sessão nova, peça: "audite este projeto com a vibe-security".

## A checagem rápida, em português
Mesmo sem instalar, confira estes pontos. Cada "não" é uma falha.

| Tema | Pergunta | Onde olhar |
|---|---|---|
| Chaves | Nenhuma chave secreta (de serviço, de pagamento, de IA) está no código que vai para o navegador ou para o app do celular? | Arquivos do front, variáveis com prefixo público (`NEXT_PUBLIC_`, `VITE_`, `EXPO_PUBLIC_`) |
| Banco | Toda tabela com dado de pessoa tem regra de acesso ligada (RLS no Supabase, regras no Firebase)? | `references/banco-supabase.md` |
| Banco | As regras checam quem é a pessoa logada, e não deixam "qualquer um logado vê tudo"? | Políticas com `true` ou sem filtro por usuário |
| Login | Toda rota do servidor que lê ou grava dado confere se a pessoa está logada e se aquele dado é dela? | Rotas de API, server actions, funções |
| Confiança no navegador | Preço, desconto, papel de administrador e limites são decididos no servidor, e não pelo que o navegador manda? | Campos como `price`, `role`, `isAdmin` vindos do formulário |
| Pagamento | A confirmação de pagamento vem do aviso do provedor (webhook) com a assinatura conferida, e não da página de "obrigado"? | Rota de webhook |
| Uso abusivo | Rotas caras (IA, envio de e-mail ou SMS, login) têm limite de tentativas? | Rotas que chamam serviços pagos |
| Arquivos | Uploads conferem tipo e tamanho, e os arquivos privados não ficam num bucket público? | Storage, buckets |
| Dados pessoais | Logs, mensagens de erro e respostas da API não devolvem dados que a tela não precisa? | Respostas da API, logs |

## Gravidade sugerida
- **Crítica:** chave secreta exposta, tabela com dado pessoal aberta para qualquer um, pagamento confirmado pelo navegador.
- **Alta:** pessoa logada consegue ver ou mudar dado de outra, rota sem checar login.
- **Média:** sem limite de tentativas, dados a mais nas respostas.
- **Baixa:** boas práticas sem risco direto hoje.
