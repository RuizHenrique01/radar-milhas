# ADR 0006: Clean Architecture com DDD e regra de dependência testada

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

O projeto deve servir de estudo de arquitetura e crescer (página web, outros canais, pipeline) sem virar um script monolítico.

## Decisão

Organizar em camadas `entrypoints → infra → application → domain`, com entidades e value objects imutáveis, portas como `Protocol` e um caso de uso com `execute()`. O teste `tests/test_architecture.py` falha se uma camada interna importar uma externa. O `tests/test_code_style.py` exige imports no topo.

## Consequências

- ✅ Regras de negócio puras e testáveis sem AWS. O modo `DRY_RUN` roda com adaptadores locais.
- ✅ Novos canais entram como adaptador, sem mexer no domínio. A página web (ADR 0011) comprovou isso.
- ⚠️ Há mais arquivos e mais cerimônia do que o tamanho do projeto exigiria.

## Alternativas consideradas

- **Script único:** mais rápido de escrever, mas ruim para estudo e para evolução.
