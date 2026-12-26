# Senhas e chaves vazadas (gitleaks)

O gitleaks procura senhas, tokens e chaves de API escritos no código e em todo o histórico do Git. É o primeiro passo de qualquer auditoria: uma chave vazada abre a porta sem precisar de nenhuma outra falha.

Ferramenta original: https://github.com/gitleaks/gitleaks (MIT).

## Instalar
Escolha um jeito:
```bash
brew install gitleaks
```
```bash
docker pull ghcr.io/gitleaks/gitleaks:latest
```
Ou baixe o programa pronto na página de versões: https://github.com/gitleaks/gitleaks/releases

## Rodar
Dentro da pasta do projeto.

Histórico inteiro do Git (o mais importante, porque uma chave apagada continua no histórico):
```bash
gitleaks git -v --redact --report-path gitleaks-relatorio.json
```
Só os arquivos da pasta, sem histórico (para pasta que não é Git, ou um export):
```bash
gitleaks dir -v --redact .
```
Com Docker:
```bash
docker run -v "$PWD":/path ghcr.io/gitleaks/gitleaks:latest git /path -v --redact
```

`--redact` esconde o valor do segredo na tela. Sempre use.

## Ler o resultado
- **Nada encontrado:** o comando termina com "no leaks found".
- **Encontrou:** cada item mostra a regra (ex.: `stripe-access-token`), o arquivo, a linha e o commit.
- **Falso alarme** (ex.: chave de exemplo, chave pública de propósito): marque com o comentário `gitleaks:allow` na linha, ou coloque o identificador do achado no arquivo `.gitleaksignore`. Só faça isso depois de ter certeza.

## Se achou uma chave de verdade
1. **Troque a chave** no painel do serviço (gere nova, cancele a antiga). Isso vem antes de tudo.
2. Coloque a nova chave numa variável de ambiente ou no cofre de segredos da hospedagem, nunca no código.
3. Confira no painel do serviço se houve uso estranho no período (cobranças, acessos).
4. Só então, se quiser, limpe o histórico do Git. Limpar sem trocar não resolve: cópias e clones antigos continuam com a chave.

**Atenção às chaves que podem ficar no navegador:** a chave "anon" ou "publishable" do Supabase e a chave pública do Firebase são feitas para ficar no app. O perigo é a chave de serviço (`service_role`, chave secreta de pagamento, chave de API de IA), que nunca pode aparecer no código do navegador.

## Barrar vazamentos novos
Antes de cada commit, com o pre-commit (https://pre-commit.com), num arquivo `.pre-commit-config.yaml` na raiz:
```yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.24.2
    hooks:
      - id: gitleaks
```
Depois rode `pre-commit autoupdate` (atualiza a versão) e `pre-commit install`.

No GitHub, a ação oficial é a Gitleaks-Action: https://github.com/gitleaks/gitleaks-action
