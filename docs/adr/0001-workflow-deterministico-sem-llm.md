# ADR 0001: Workflow determinístico, sem agente nem LLM

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

O objetivo é ser avisado de promoções de milhas que duram poucas horas. Dava para resolver com um agente de IA que lê e julga cada post, ou com um fluxo fixo de passos. O projeto também é estudo de AWS e Terraform, então precisa ser simples de entender, testar e manter.

## Decisão

Começar com um **workflow determinístico**: ler feeds → classificar por regras de palavras-chave → deduplicar → avisar. Nenhuma chamada a LLM no caminho principal.

## Consequências

- ✅ Custo zero de inferência, resultado previsível e fácil de testar com `unittest`.
- ✅ Cada regra é explícita e fica num único arquivo (`category_catalog.py`).
- ⚠️ Regras de palavra-chave erram nas bordas: títulos sem os termos esperados ficam de fora (ver ADR 0012).
- 🔜 Classificação com LLM fica no roadmap, só se fizer falta.

## Alternativas consideradas

- **Agente com LLM:** mais flexível, mas caro, não determinístico e difícil de testar. Rejeitado para o começo.
