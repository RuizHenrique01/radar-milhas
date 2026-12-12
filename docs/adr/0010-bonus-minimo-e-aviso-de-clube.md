# ADR 0010: Transferência Livelo → LATAM Pass só com bônus mínimo, com aviso de clube

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

Transferir Livelo para LATAM Pass só compensa com bônus alto. O critério do Affonso é 100% ou mais. Os blogs costumam anunciar o percentual de quem assina clube, que é maior que o dos demais.

## Decisão

A categoria `transfer` descarta promoções cujo **maior percentual no título** fique abaixo de `min_bonus` (padrão **100**). Promoções sem percentual passam. Quando `club_member = false`, o alerta traz um aviso para conferir o bônus de não assinantes.

## Consequências

- ✅ Só chegam transferências que valem a pena.
- ⚠️ O maior percentual costuma ser o de assinantes. Uma promoção "100% clube / 70% demais" passa para quem não assina, por isso existe o aviso.
- ⚠️ A transferência barrada pelo mínimo é descartada de vez e não cai em outra categoria (ver ADR 0012).

## Alternativas consideradas

- **Alertar todo percentual:** gera ruído com promoções que não valem a transferência.
