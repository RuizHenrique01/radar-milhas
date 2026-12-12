# ADR 0013: EventBridge Scheduler com fuso de Manaus, rodando só das 06h às 22h

- **Status:** Aceita (substitui o agendamento da ADR 0003)
- **Data:** 2026-12-12

## Contexto

Rodar de madrugada não tem utilidade: ninguém lê o alerta, e os blogs quase não publicam nesse horário. A regra clássica do EventBridge só entende UTC. A janela 06h–22h de Manaus (UTC-4) atravessa a meia-noite em UTC, o que deixaria o cron confuso.

## Decisão

Trocar a regra clássica por **`aws_scheduler_schedule`** com `schedule_expression_timezone = "America/Manaus"` (variável `schedule_timezone`). O padrão é `cron(0 6-22/2 * * ? *)`, e a configuração atual roda a cada 3h, das 06h às 21h. O Scheduler usa um papel IAM próprio, que só pode invocar essa Lambda e só aceita agendamentos da própria conta (`aws:SourceAccount`). São no máximo 2 novas tentativas, em até 1h.

## Consequências

- ✅ Cron legível em horário local, e menos execuções (~270/mês em vez de ~360).
- ✅ Recurso mais moderno, com retry configurável.
- ⚠️ Mais um papel IAM para manter.
- ⚠️ O `terraform apply` remove a regra, o target e a permissão antigos e cria os novos.

## Alternativas consideradas

- **Cron em UTC na regra clássica:** funciona (`cron(0 1,10,13,16,19,22 * * ? *)`), mas é ilegível e fácil de errar.
- **Filtrar o horário dentro da Lambda:** paga execuções que não fazem nada.
