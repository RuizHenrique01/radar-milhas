# ADR 0004: Canal de alerta: e-mail via Amazon SES

- **Status:** Aceita
- **Data:** 2026-12-06

## Contexto

É preciso avisar quando surgir algo relevante. As opções eram e-mail, Telegram, WhatsApp e push.

## Decisão

Enviar um **e-mail agrupado por categoria** pelo **Amazon SES**, em modo sandbox, com remetente e destinatário verificados (de preferência o mesmo endereço). O e-mail tem versão em texto e em HTML.

## Consequências

- ✅ Integra nativamente com a AWS e com o IAM (condição `ses:FromAddress`).
- ✅ O sandbox (200 e-mails/dia, só para endereços verificados) basta para uso pessoal.
- ⚠️ Remetente `@gmail.com` saindo da Amazon aparece como "via amazonses.com" e pode cair no spam. A solução definitiva é um domínio próprio com DKIM (no roadmap).

## Alternativas consideradas

- **Telegram/WhatsApp:** exigem bot, token e mais um serviço externo.
- **Push no celular:** exigiria um app.
