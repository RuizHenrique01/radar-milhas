# radar-milhas

Monitor pessoal de promoções de milhas (Livelo → LATAM Pass). Lê RSS de blogs de milhas, classifica as promoções por categoria, envia alerta por e-mail e atualiza uma página web (S3 + CloudFront). Projeto também serve de estudo de AWS, Terraform e DevOps.

## Arquitetura

O projeto segue **Clean Architecture** com conceitos de **DDD** (entidades, value objects, serviços de domínio, portas e adaptadores).

### Regra de dependência

```
entrypoints  →  infra  →  application  →  domain
 (externo)                                (núcleo)
```

- Cada camada só pode importar as camadas **à direita** dela. Nunca o contrário.
- `domain` não importa nada do projeto nem bibliotecas externas (só stdlib).
- `application` conhece apenas `domain`. Não importa `infra`, `entrypoints`, boto3 ou botocore.
- `infra` implementa as portas de `application` e pode usar `domain`. Não importa `entrypoints`.
- `entrypoints` é o único lugar que conhece todas as camadas e monta as dependências.
- O teste `tests/test_architecture.py` **falha** se essa regra for quebrada. Nunca o desative para "fazer passar".

### Propósito de cada pasta

| Pasta | Camada | Propósito | O que vai aqui | O que NÃO vai aqui |
|---|---|---|---|---|
| `src/domain/` | Domínio | Coração do negócio: regras sobre promoções de milhas, independentes de tecnologia | — | AWS, HTTP, formatação, leitura de env vars |
| `src/domain/entities/` | Domínio | Objetos com identidade própria | `Promotion` (identificada pelo link), aliases de agrupamento | Lógica de persistência |
| `src/domain/value_objects/` | Domínio | Objetos imutáveis definidos pelo valor | `Category` e suas regras de correspondência | Estado mutável |
| `src/domain/services/` | Domínio | Regras que envolvem mais de um objeto ou que não pertencem a um só | `promotion_classifier` (classificar, agrupar), `category_catalog` (categorias e palavras-chave) | Chamadas externas |
| `src/application/` | Aplicação | Orquestra o domínio para cumprir um objetivo do usuário | — | Detalhes de AWS, HTTP, e-mail |
| `src/application/ports/` | Aplicação | Contratos (`Protocol`) do que o caso de uso precisa do mundo externo | `PromotionSource`, `SeenPromotionsRepository`, `Notifier`, `PagePublisher` | Implementações |
| `src/application/use_cases/` | Aplicação | Um arquivo por caso de uso, com método `execute()` | `MonitorPromotions` | Regras de negócio puras (vão para `domain`) |
| `src/application/dtos/` | Aplicação | Dados de entrada/saída dos casos de uso, sem comportamento | `MonitorResult` | Entidades de domínio |
| `src/infra/` | Infraestrutura | Adaptadores que implementam as portas e falam com o mundo externo | — | Regras de negócio |
| `src/infra/feeds/` | Infraestrutura | Coleta de dados via HTTP | `RssClient` | — |
| `src/infra/aws/` | Infraestrutura | Integração com serviços AWS via boto3 | `DynamoDbSeenPromotions`, `SesNotifier`, `S3PagePublisher` | — |
| `src/infra/formatters/` | Infraestrutura | Transforma dados em formato de entrega (texto, HTML) | `alert_formatter` (e-mail), `page_formatter` (página web) | Decidir o que é relevante |
| `src/infra/local/` | Infraestrutura | Adaptadores sem AWS para `DRY_RUN` e testes | `InMemoryRepository`, `ConsoleNotifier`, `FilePagePublisher` | — |
| `src/entrypoints/` | Entrada (composition root) | Porta de entrada do sistema: lê configuração, escolhe adaptadores, executa o caso de uso e converte a resposta | `lambdas/<nome>/handler.py`; no futuro `cli/`, `api/` | Regras de negócio, acesso direto a AWS |
| `src/requirements.txt` | — | Dependências de runtime | — | Dependências de dev |
| `tests/` | — | Espelho exato de `src/`, só com testes (`unittest`, stdlib) + `test_architecture.py` (regra de dependência) e `test_code_style.py` (imports no topo) | — | Código de produção |
| `terraform/` | — | Todos os recursos AWS. A Lambda empacota a pasta `src/` inteira. `page.tf` tem o bucket da página e o CloudFront | — | Segredos, `.tfvars` reais |

### Fluxo

EventBridge Scheduler (06h–22h, horário de Manaus) → `entrypoints/.../handler.py` → `MonitorPromotions.execute()` → `RssClient.fetch()` → `classify()` (domínio) → `DynamoDbSeenPromotions.register_if_new()` → `group_by_category()` (domínio) → `SesNotifier.send()` → `S3PagePublisher.publish()` (todas as promoções relevantes, não só as novas; falha aqui só gera log) → `MonitorResult` → `dict` para a Lambda.

### Onde colocar algo novo

- **Nova regra de negócio** (ex.: outro filtro, nova categoria) → `domain/services/` ou `domain/value_objects/`.
- **Nova categoria ou palavra-chave** → `domain/services/category_catalog.py`.
- **Novo objetivo do usuário** (ex.: relatório semanal) → novo caso de uso em `application/use_cases/` + DTO em `application/dtos/`.
- **Novo recurso externo** (ex.: Telegram, S3, outra API) → porta em `application/ports/` + adaptador em `infra/<área>/` + teste em `tests/infra/<área>/`.
- **Nova forma de executar** (ex.: CLI, outra Lambda) → `entrypoints/<tipo>/`.
- Em todos os casos: teste no caminho equivalente em `tests/`.
- **Decisão de arquitetura** (novo serviço AWS, mudança de regra de negócio relevante, troca de abordagem) → nova ADR em `docs/adr/`, seguindo o `docs/adr/README.md`.

## Comandos

```bash
# Dependências locais
pip install -r src/requirements.txt

# Testes (da raiz do projeto) — inclui os testes de arquitetura e de estilo
# Requer as dependências instaladas (pip install -r src/requirements.txt)
PYTHONPATH=src python -m unittest discover -s tests -t . -v

# Rodar localmente sem AWS (dentro de src/)
DRY_RUN=1 python -m entrypoints.lambdas.promotion_monitor.handler
# A página de prévia é gravada na pasta temporária (radar-milhas.html) ou em PAGE_FILE

# Terraform
terraform -chdir=terraform init
terraform -chdir=terraform fmt -recursive
terraform -chdir=terraform validate
terraform -chdir=terraform plan

# Ativar o pre-commit (uma vez por clone)
git config core.hooksPath .githooks
```

## Idioma

- **Código em inglês**: nomes de arquivos e pastas, classes, funções, variáveis, constantes, testes, recursos e variáveis do Terraform, comentários, docstrings e mensagens de log.
- **Em pt-BR**:
  - Textos exibidos ao usuário (e-mail de alerta, mensagens do pre-commit).
  - Palavras-chave e títulos em `category_catalog.py` (precisam casar com os blogs brasileiros).
  - Documentação e regras: README, CLAUDE.md e skills em `.claude/skills/`.
- Ao criar ou renomear algo, siga essa divisão. Não traduza nomes de serviços ou marcas (Livelo, LATAM Pass).

## Convenções

- Python 3.12, só stdlib + boto3. Não adicionar dependência sem necessidade clara.
- `snake_case` no Python e no Terraform; classes em `PascalCase`.
- **Imports sempre no início do arquivo**, logo após a docstring do módulo. Nunca dentro de funções, métodos, classes, `if` ou `try/except`, nem depois de qualquer outro código.
  - Ordem dos grupos, separados por uma linha em branco: `from __future__` → stdlib → bibliotecas externas (boto3) → módulos do projeto (`domain`, `application`, `infra`, `entrypoints`).
  - Dentro de cada grupo, ordem alfabética.
  - Sem imports opcionais: as dependências de `src/requirements.txt` precisam estar instaladas para rodar os testes.
  - O teste `tests/test_code_style.py` **falha** se algum import estiver fora do topo, em `src/` ou em `tests/`.
- Entidades, value objects e DTOs são `@dataclass(frozen=True)`.
- Portas são `typing.Protocol`; adaptadores não precisam herdar delas (tipagem estrutural).
- Casos de uso recebem as portas no construtor e expõem `execute()`. Retornam DTO, nunca `dict` solto.
- Adaptadores de `infra` recebem o client por injeção (`client=None`) para permitir mock.
- Configuração só é lida em `entrypoints` (classe `Settings`). Nenhuma outra camada lê `os.environ`.
- Toda mudança em `src/` vem com teste no caminho equivalente em `tests/`.
- IAM com menor privilégio; todo recurso recebe as `default_tags`.
- Entradas externas (feeds) são não confiáveis: só HTTPS, timeout e HTML escapado.

## Contexto do usuário (para decisões de produto)

- Acumula Livelo via compra de pontos e shopping (Amazon, Mercado Livre, Uber, Localiza).
- Transfere para LATAM Pass só com bônus ≥ 100%. Ainda não assina clube (planeja assinar).
- O radar foca em acumular e resgatar milhas, sem filtro de destino. Quer economizar também em hospedagem (com pontos Livelo).
- Canal de alerta: e-mail. Também consulta a página web das promoções atuais (URL no output `page_url`).

## Regras importantes

- **Nunca** commitar `*.tfstate`, `*.tfvars` (só `.tfvars.example`), `.env` ou credenciais.
- **Não executar** `terraform apply` ou `destroy` — sugira o comando para o Affonso rodar.
- Coletar só de fontes públicas (RSS). Não automatizar login, compra ou scraping nos sites da Livelo/LATAM.
- Antes de propor mudanças grandes, perguntar. O projeto deve começar simples (workflow, não agente).

## Skills do projeto

- `/guardiao-de-segredos` — verifica informações sensíveis no que está em stage. Roda automaticamente no pre-commit.
- `/revisao-de-codigo` — revisão com foco em vulnerabilidades, boas práticas e Clean Architecture.

## Roadmap

1. MVP rodando da máquina local (estado Terraform local)
2. Ajustar filtros com base nos alertas reais
3. Backend S3 + GitHub Actions com OIDC (plan no PR, apply no merge)
4. Avaliar LLM para classificar promoções — só se fizer falta
