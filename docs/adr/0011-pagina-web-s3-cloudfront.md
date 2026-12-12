# ADR 0011: Página web das promoções em S3 + CloudFront

- **Status:** Aceita
- **Data:** 2026-12-08

## Contexto

O e-mail mostra só as novidades. Faltava um lugar para ver todas as promoções relevantes do momento, de qualquer dispositivo.

## Decisão

A cada execução, a Lambda gera um `index.html` com **todas** as promoções relevantes (não só as novas) e grava num **bucket S3 privado**, servido por **CloudFront** com OAC, HTTPS obrigatório e cabeçalhos de segurança. A página é opcional (sem `PAGE_BUCKET`, o radar só envia e-mail). Uma falha ao publicar só gera log e não impede o alerta.

## Consequências

- ✅ Acesso de qualquer lugar, inclusive do celular, sem expor o bucket.
- ✅ Implementada como nova porta (`PagePublisher`) com adaptadores S3 e arquivo local, sem tocar no domínio.
- ⚠️ O CloudFront leva minutos para propagar, e o cache de 5 minutos atrasa um pouco as atualizações.

## Alternativas consideradas

- **Bucket S3 público com website hosting:** sem HTTPS próprio e com o bucket exposto.
- **Página dinâmica (API + Lambda):** desnecessária para conteúdo que muda só a cada execução.
