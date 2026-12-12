# ADR 0008: Segurança: privilégio mínimo e verificação de segredos no commit

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

O repositório pode ir para o GitHub, e a Lambda tem permissões na conta AWS. Vazar credenciais ou dar permissão demais são os riscos principais.

## Decisão

- **IAM com privilégio mínimo:** a Lambda pode só gravar logs no seu log group, fazer `PutItem` na sua tabela, `PutObject` no `index.html` da página e `SendEmail` a partir do remetente configurado.
- **Pre-commit** (`.githooks/pre-commit`) rodando a skill `guardiao-de-segredos` do Claude Code, com verificação por regex quando o Claude não está instalado.
- `.tfstate`, `.tfvars` e `.env` nunca são commitados. Só o `.tfvars.example`.

## Consequências

- ✅ Um vazamento da Lambda tem raio de impacto pequeno.
- ✅ Credenciais são barradas antes de chegar ao Git.
- ⚠️ `ses:SendEmail` precisa de `Resource "*"`, e a restrição é feita pela condição `ses:FromAddress`.

## Alternativas consideradas

- **Políticas gerenciadas amplas** (ex.: `AmazonSESFullAccess`): mais simples, mas inseguras.
