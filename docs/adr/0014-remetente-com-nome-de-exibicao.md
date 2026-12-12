# ADR 0014: Remetente do e-mail com nome de exibição "Radar de Milhas"

- **Status:** Aceita
- **Data:** 2026-12-12

## Contexto

O alerta chegava com o próprio endereço do Affonso como remetente. Na caixa de entrada parecia um e-mail dele mesmo, e não do radar.

## Decisão

O `SesNotifier` envia com `Source = "Radar de Milhas <email_from>"`, montado com `email.utils.formataddr`, que codifica nomes com acento. O nome é configurável (`email_from_name` no Terraform e `EMAIL_FROM_NAME` na Lambda). Com nome vazio, volta ao endereço puro.

## Consequências

- ✅ Alertas fáceis de reconhecer e de filtrar no Gmail.
- ✅ A condição IAM `ses:FromAddress` continua valendo, porque compara só o endereço.
- 🔜 Ainda falta a verificação de autenticidade do e-mail (medo de phishing com cópia do projeto) e o domínio próprio com DKIM.

## Alternativas consideradas

- **Domínio próprio já agora:** resolveria também o "via amazonses.com", mas exige configurar DNS e DKIM. Fica para depois.
