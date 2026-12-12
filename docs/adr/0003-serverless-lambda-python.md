# ADR 0003: Execução serverless: AWS Lambda com Python 3.12

- **Status:** Aceita (agendamento substituído pela ADR 0013)
- **Data:** 2026-12-06

## Contexto

O radar roda poucas vezes por dia, por poucos segundos. Manter um servidor ligado seria desperdício. O projeto é estudo de AWS.

## Decisão

Uma **Lambda** (`promotion_monitor`, Python 3.12, 128 MB, timeout 60 s) disparada por **agendamento do EventBridge** (`rate(2 hours)`). Dependências: só stdlib e boto3.

## Consequências

- ✅ Fica dentro do free tier (algumas centenas de execuções por mês).
- ✅ Sem dependências externas: empacotamento simples (o zip da pasta `src/`).
- ⚠️ A regra clássica do EventBridge só entende UTC e roda o dia inteiro. Isso foi revisto na ADR 0013.

## Alternativas consideradas

- **EC2 ou container sempre ligado:** caro e excessivo para o volume.
- **Cron na máquina pessoal:** não roda com o computador desligado.
