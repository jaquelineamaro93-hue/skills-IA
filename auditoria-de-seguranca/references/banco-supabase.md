# Regras do banco Supabase e Postgres (splinter)

O splinter é o conjunto de checagens do próprio Supabase para o banco: tabela sem regra de acesso, regra que libera tudo, coluna sensível exposta na API, função perigosa liberada para quem não está logado, entre outras. São consultas em SQL, que só leem e não mudam nada.

Original: https://github.com/supabase/splinter (licença PostgreSQL). Documentação de cada checagem: https://supabase.github.io/splinter

## Três jeitos de rodar
1. **Mais fácil:** no painel do Supabase, abra "Advisors" e veja as recomendações de segurança e de desempenho. O painel usa essas checagens.
2. **Pelo agente:** se o conector do Supabase estiver ligado, peça as recomendações de segurança do projeto (ferramenta de advisors).
3. **Direto no banco:** copie o arquivo `splinter.sql` do repositório e rode no editor de SQL. Se o projeto expõe outros esquemas além do `public` na API, ajuste antes:
```sql
set pgrst.db_schemas = 'public, outro_esquema';
```

## As checagens que mais importam para segurança
| Checagem | O que quer dizer | Gravidade comum |
|---|---|---|
| `rls_disabled_in_public` | Tabela na API sem regra de acesso: qualquer pessoa com a chave pública lê e grava | Crítica |
| `sensitive_columns_exposed` | Coluna com cara de dado sensível (CPF, senha, token) exposta sem proteção | Crítica |
| `rls_policy_always_true` | Regra que libera tudo (`using (true)`) para gravação | Alta |
| `auth_users_exposed` | Dados de login dos usuários aparecem pela API | Crítica |
| `policy_exists_rls_disabled` | Regras escritas, mas a proteção da tabela está desligada | Alta |
| `rls_enabled_no_policy` | Proteção ligada sem regra: ninguém acessa (é seguro, mas costuma quebrar o app) | Baixa |
| `security_definer_view` | View que passa por cima das regras de acesso | Alta |
| `anon_security_definer_function_executable` | Função com poder de administrador que quem não está logado pode chamar | Alta |
| `public_bucket_allows_listing` | Bucket público em que dá para listar todos os arquivos | Média a alta |
| `rls_references_user_metadata` | Regra que confia em dado que a própria pessoa pode editar | Alta |
| `function_search_path_mutable` | Função vulnerável a troca de esquema | Média |

## Como corrigir sem quebrar o app
- Ligue a proteção e escreva a regra pelo dono do dado, por exemplo `auth.uid() = user_id`.
- Teste com dois usuários de teste: um não pode ver nem mudar o dado do outro.
- Faça a mudança numa branch ou num projeto de teste antes de aplicar em produção, e guarde a migração no código.
- Nunca use a chave de serviço no navegador para "resolver" um erro de permissão.
