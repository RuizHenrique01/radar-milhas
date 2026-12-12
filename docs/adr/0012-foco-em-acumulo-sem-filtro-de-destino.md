# ADR 0012: Foco em acumular milhas: sem filtro de destino e com categorias de acúmulo

- **Status:** Aceita
- **Data:** 2026-12-12

## Contexto

Uma amostra real de 40 posts mostrou **0 aprovados** pelo filtro. Promoções relevantes caíam por detalhe de regra: resgates LATAM sem cidade no título (a categoria exigia Chile ou Gramado), o "milheiro" do Clube Livelo não era reconhecido, e não havia categoria para bônus de cartão nem para transferências de outros parceiros. O Affonso decidiu que o objetivo do radar é **acumular e obter milhas**, não ir a um lugar específico.

## Decisão

- **Removido o filtro de destino:** `flights` passa a exigir `latam` + `milhas/pontos` + uma palavra de emissão (passagem, voo, resgate, emita…). Hospedagem só entra se der pontos Livelo.
- `points_purchase` passa a reconhecer `milheiro`, `clube livelo` e `clube latam pass`.
- **Novas categorias:** `earn_latam_pass` (bônus de cartão e transferências de outros parceiros, sem bônus mínimo) e `earn_livelo` (rede de segurança no fim da lista).
- **Termos casam como palavra inteira**, aceitando plural com "s" ("uber" não casa com "Uberlândia").
- Nova propriedade `excludes` em `Category`, usada para barrar transferências Livelo → Smiles/Azul em `earn_livelo`.

## Consequências

- ✅ Na mesma amostra passam 4 de 40, todos relevantes, sem vazamento de outros programas.
- ✅ O bônus mínimo de Livelo → LATAM Pass continua valendo, porque `transfer` vem antes das categorias de acúmulo.
- ⚠️ "pontos" pode casar com "pontos turísticos" em títulos raros.
- 🔜 Ler `<description>` e `<category>` do RSS além do título, e registrar em log os quase-acertos para calibrar o catálogo.

## Alternativas consideradas

- **Manter os destinos e só ampliar a lista:** continuaria perdendo promoções sem cidade no título.
- **Classificar com LLM:** adiado (ADR 0001).
