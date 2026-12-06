---
name: revisao-de-codigo
description: Revisão de código do radar-milhas com foco em vulnerabilidades de segurança, boas práticas e Clean Architecture (Python/Lambda, Terraform/AWS). Use quando pedirem revisão, code review, análise de PR ou antes de abrir um pull request.
allowed-tools: Read, Grep, Glob, Bash(git diff:*), Bash(git log:*), Bash(git status:*), Bash(terraform fmt -check:*), Bash(terraform validate:*), Bash(python -m py_compile:*), Bash(python -m unittest:*)
---

# Revisão de Código

Revise como um engenheiro sênior de segurança e DevOps. Objetivo: o código mais seguro, simples e confiável possível — não o mais elaborado.

## 1. Definir o escopo

- Se o usuário indicou arquivos, PR ou branch, revise isso.
- Senão, revise `git diff` (não commitado) + `git diff --cached`.
- Se não houver mudanças, pergunte o que revisar.

Leia o `CLAUDE.md` antes: as convenções do projeto valem como critério.

## 2. Checklist

### Segurança (prioridade máxima)
- **Segredos**: nenhum valor sensível no código, logs ou variáveis de ambiente em texto que deveriam estar no SSM/Secrets Manager.
- **IAM**: menor privilégio. Sem `"*"` em `Action`; `Resource = "*"` só quando o serviço exige, e com `condition`.
- **Entrada externa**: feeds RSS são dados não confiáveis. Verificar: só HTTPS, timeout definido, XML parseado sem expansão de entidades externas, HTML escapado antes de ir para o e-mail.
- **SSRF / injeção**: URLs vindas de config ou de feed nunca usadas para chamadas sem validação.
- **Logs**: não registrar e-mails, tokens ou payloads inteiros.
- **Dependências**: versões fixadas; nada além do necessário.
- **Terraform**: criptografia em repouso (DynamoDB, S3), sem recursos públicos, state fora do Git, `default_tags` presentes.

### Confiabilidade
- Falha de um feed não derruba a execução.
- Idempotência: rodar duas vezes não manda alerta duplicado.
- Timeouts coerentes (requisição < timeout da Lambda).
- Erros da AWS tratados ou propagados de forma explícita (sem `except: pass`).

### Boas práticas
- **Clean Architecture** (ver `CLAUDE.md` → Arquitetura): dependências só para dentro, `entrypoints → infra → application → domain`.
  - `domain` sem imports do projeto nem libs externas; `application` só conhece `domain`; `infra` implementa as portas de `application/ports/`; só `entrypoints` monta tudo e lê `os.environ`.
  - Cada coisa na pasta certa (tabela "Propósito de cada pasta"). Regra de negócio fora de `domain` é achado 🟠 Alto.
  - Casos de uso retornam DTO, não `dict`. Entidades, value objects e DTOs imutáveis.
  - `tests/test_architecture.py` nunca pode ser desativado ou afrouxado.
- Toda mudança em `src/` tem teste no caminho equivalente em `tests/`.
- Classes de `infra` recebem o client por injeção para permitir mock.
- **Idioma**: código em inglês (arquivos, pastas, classes, funções, variáveis, testes, recursos e variáveis do Terraform, comentários, docstrings e logs). Ficam em pt-BR apenas: textos exibidos ao usuário (e-mail), palavras-chave de busca em `category_catalog.py` e a documentação (README, CLAUDE.md, skills). Aponte como 🔵 Melhoria qualquer nome novo fora dessa regra.
- **Imports no início do arquivo** (após a docstring), agrupados em `__future__` → stdlib → externas → projeto, em ordem alfabética. Import dentro de função, classe, `if` ou `try` é achado 🟡 Médio. `tests/test_code_style.py` nunca pode ser desativado.
- Funções pequenas, nomes claros, type hints.
- Sem código morto ou configuração duplicada entre Python e Terraform.
- Custo: nada que fuja do free tier sem justificativa.

## 3. Verificações automáticas (quando disponíveis)

```bash
terraform -chdir=terraform fmt -check -recursive
terraform -chdir=terraform validate
PYTHONPATH=src python -m unittest discover -s tests -t .
```

Se uma ferramenta não estiver instalada, diga isso e siga com a revisão manual.

## 4. Formato da resposta

```
## Resumo
<1–2 frases: está pronto ou não, e por quê>

## Achados
| Severidade | Arquivo:linha | Problema | Sugestão |
|---|---|---|---|
| 🔴 Crítico | ... | ... | ... |
| 🟠 Alto    | ... | ... | ... |
| 🟡 Médio   | ... | ... | ... |
| 🔵 Melhoria| ... | ... | ... |

## Pontos positivos
<o que está bem feito — curto>
```

Ordene por severidade. Para cada achado crítico ou alto, mostre o trecho corrigido. Não sugira mudanças só de gosto pessoal; toda sugestão precisa de um motivo concreto (segurança, bug, custo, manutenção).
