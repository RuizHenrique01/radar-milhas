# ADR 0009: Idioma: código em inglês, documentação e textos ao usuário em pt-BR

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

O usuário e os blogs são brasileiros, mas código em inglês é o padrão do mercado.

## Decisão

Código, nomes, comentários, logs e recursos do Terraform em **inglês**. README, CLAUDE.md, skills, ADRs, textos do e-mail e da página, e as **palavras-chave do catálogo** em **pt-BR**, porque precisam casar com os títulos dos blogs.

## Consequências

- ✅ Código legível para qualquer pessoa. Alertas e regras no idioma de quem usa.
- ⚠️ Quem contribui precisa lembrar da divisão (está documentada no CLAUDE.md).

## Alternativas consideradas

- **Tudo em pt-BR** ou **tudo em inglês:** pior para o código ou para o usuário.
