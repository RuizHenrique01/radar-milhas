# Architecture Decision Records (ADRs)

Registro das decisões de arquitetura do radar-milhas, em ordem cronológica.

As ADRs 0001 a 0010 foram escritas retroativamente em 2026-12-12, a partir do commit inicial, do README e do CLAUDE.md. A data em cada uma é a de quando a decisão entrou no projeto.

| # | Decisão | Data | Status |
|---|---|---|---|
| [0001](0001-workflow-deterministico-sem-llm.md) | Workflow determinístico, sem agente nem LLM | 2026-12-06 | Aceita |
| [0002](0002-fonte-de-dados-rss-publico.md) | Fonte de dados: RSS público dos blogs de milhas | 2026-12-06 | Aceita |
| [0003](0003-serverless-lambda-python.md) | Execução serverless: AWS Lambda com Python 3.12 | 2026-12-06 | Aceita (agendamento substituído pela ADR 0013) |
| [0004](0004-alerta-por-email-ses.md) | Canal de alerta: e-mail via Amazon SES | 2026-12-06 | Aceita |
| [0005](0005-deduplicacao-dynamodb-ttl.md) | Deduplicação de alertas com DynamoDB e TTL | 2026-12-06 | Aceita |
| [0006](0006-clean-architecture-ddd.md) | Clean Architecture com DDD e regra de dependência testada | 2026-12-06 | Aceita |
| [0007](0007-terraform-state-local.md) | Infraestrutura como código com Terraform, state local na fase 1 | 2026-12-06 | Aceita |
| [0008](0008-seguranca-privilegio-minimo-e-segredos.md) | Segurança: privilégio mínimo e verificação de segredos no commit | 2026-12-06 | Aceita |
| [0009](0009-idioma-codigo-ingles-docs-ptbr.md) | Idioma: código em inglês, documentação e textos ao usuário em pt-BR | 2026-12-06 | Aceita |
| [0010](0010-bonus-minimo-e-aviso-de-clube.md) | Transferência Livelo → LATAM Pass só com bônus mínimo, com aviso de clube | 2026-12-06 | Aceita |
| [0011](0011-pagina-web-s3-cloudfront.md) | Página web das promoções em S3 + CloudFront | 2026-12-08 | Aceita |
| [0012](0012-foco-em-acumulo-sem-filtro-de-destino.md) | Foco em acumular milhas: sem filtro de destino e com categorias de acúmulo | 2026-12-12 | Aceita |
| [0013](0013-eventbridge-scheduler-janela-local.md) | EventBridge Scheduler com fuso de Manaus, rodando só das 06h às 22h | 2026-12-12 | Aceita (substitui o agendamento da ADR 0003) |
| [0014](0014-remetente-com-nome-de-exibicao.md) | Remetente do e-mail com nome de exibição "Radar de Milhas" | 2026-12-12 | Aceita |

## Como criar uma nova ADR

1. Copie o formato de uma ADR existente, com o próximo número (`NNNN-titulo-curto.md`).
2. Preencha **Contexto**, **Decisão**, **Consequências** e **Alternativas consideradas**.
3. ADRs aceitas não são reescritas. Se a decisão mudar, crie uma nova ADR e marque a antiga como "Substituída pela ADR NNNN".
4. Adicione a linha na tabela acima.
