# ADR 0005: Deduplicação de alertas com DynamoDB e TTL

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

O radar relê os mesmos feeds a cada execução, e o mesmo post apareceria em vários alertas seguidos.

## Decisão

Guardar o **link** de cada promoção já alertada numa tabela **DynamoDB** (on-demand, criptografada). A gravação usa `ConditionExpression attribute_not_exists(link)`, que registra e verifica numa única operação. Os itens expiram por **TTL de 30 dias**.

## Consequências

- ✅ Uma única permissão (`dynamodb:PutItem`) e uma única chamada por item.
- ✅ A tabela se limpa sozinha e o custo fica perto de zero.
- ⚠️ O mesmo post publicado nos dois blogs tem links diferentes e gera dois alertas.

## Alternativas consideradas

- **Arquivo no S3:** exigiria ler e regravar o arquivo inteiro e lidar com concorrência.
- **Sem deduplicação:** alertas repetidos a cada execução.
