# ADR 0007: Infraestrutura como código com Terraform, state local na fase 1

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

Todos os recursos AWS precisam ser reproduzíveis e versionados. O projeto é estudo de IaC.

## Decisão

Declarar tudo em **Terraform** (`terraform/`), com `default_tags` em todos os recursos. Na fase 1 o **state fica local**. O backend S3 com lock está preparado em `versions.tf` para a fase do pipeline.

## Consequências

- ✅ Infra revisável em diff e recriável do zero.
- ⚠️ Com state local, só a máquina do Affonso consegue aplicar. O arquivo `.tfstate` nunca vai para o Git.
- 🔜 Migrar para backend S3 junto com o GitHub Actions com OIDC.

## Alternativas consideradas

- **Console da AWS na mão:** não reproduzível.
- **CloudFormation/CDK:** viáveis, mas Terraform era o foco de estudo.
