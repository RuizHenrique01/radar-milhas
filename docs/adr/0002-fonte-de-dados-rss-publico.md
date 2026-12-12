# ADR 0002: Fonte de dados: RSS público dos blogs de milhas

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

As promoções aparecem nos sites da Livelo e da LATAM e são repercutidas por blogs de milhas. Acessar os sites oficiais exigiria scraping ou login automatizado.

## Decisão

Coletar **só de RSS público** dos blogs (Melhores Destinos e Passageiro de Primeira), configuráveis pela variável `FEEDS`. Nada de login, compra ou scraping nos sites da Livelo/LATAM.

## Consequências

- ✅ Formato estável, feito para ser lido por programas, sem risco de violar termos de uso.
- ✅ Entradas tratadas como não confiáveis: só HTTPS, timeout e HTML escapado.
- ⚠️ Os blogs são generalistas: a maior parte dos posts é ruído e precisa de filtro.
- ⚠️ O radar depende do que os blogs publicam e de quando publicam.
- ⚠️ Alguns feeds devolvem poucos itens (o Melhores Destinos traz só 10), então a frequência de execução importa.

## Alternativas consideradas

- **Scraping dos sites oficiais:** frágil a mudanças de layout e arriscado nos termos de uso.
- **APIs oficiais:** não existem publicamente.
