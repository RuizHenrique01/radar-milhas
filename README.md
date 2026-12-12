<div align="center">

# ✈️ radar-milhas

**Seu radar pessoal de promoções de milhas Livelo → LATAM Pass.**
Fica de olho nos blogs de milhas e te avisa por e-mail quando aparece algo que vale a pena.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?logo=awslambda&logoColor=white)
![Amazon SES](https://img.shields.io/badge/Amazon-SES-DD344C?logo=amazonsimpleemailservice&logoColor=white)
![DynamoDB](https://img.shields.io/badge/Amazon-DynamoDB-4053D6?logo=amazondynamodb&logoColor=white)
![Terraform](https://img.shields.io/badge/IaC-Terraform-7B42BC?logo=terraform&logoColor=white)
![Clean Architecture](https://img.shields.io/badge/Arquitetura-Clean%20%2B%20DDD-2E7D32)
![Free Tier](https://img.shields.io/badge/Custo-Free%20Tier-success)

</div>

---

## 📑 Sumário

- [Por que existe](#por-que-existe)
- [O que ele monitora](#o-que-ele-monitora)
- [Como funciona](#como-funciona)
- [Arquitetura](#arquitetura)
- [Começando](#comecando)
- [Configuração](#configuracao)
- [Como o e-mail é enviado](#como-o-email-e-enviado)
- [Desenvolvimento](#desenvolvimento)
- [Custo](#custo)
- [Roadmap](#roadmap)
- [FAQ](#faq)

---

<a id="por-que-existe"></a>

## 💡 Por que existe

No mundo das milhas, as melhores oportunidades **duram horas, às vezes poucos dias**:

- 🔁 Transferência bonificada Livelo → LATAM Pass com **100% de bônus** (os mesmos pontos viram o dobro de milhas)
- 💰 Compra de pontos com desconto agressivo
- 🛒 Lojas parceiras pagando **muito mais pontos por real** que o normal
- ✈️ Resgates baratos em milhas LATAM Pass

Quem não está olhando na hora certa perde. O **radar-milhas** faz esse trabalho por você: lê os principais blogs de milhas a cada 2 horas, filtra só o que interessa e manda um e-mail organizado.

> [!NOTE]
> O radar **só avisa**. Ele não acessa sua conta Livelo ou LATAM, não faz login, não compra nada. A decisão de transferir, comprar ou resgatar é sempre sua.

---

<a id="o-que-ele-monitora"></a>

## 🎯 O que ele monitora

| | Categoria | O que entra | Por que importa |
|:-:|---|---|---|
| 🔁 | **Transferência bonificada** | Livelo → LATAM Pass com bônus ≥ `min_bonus` (padrão **100%**) | É o maior multiplicador de milhas |
| 💰 | **Compra de pontos** | Livelo ou LATAM Pass vendendo pontos/milhas com desconto | Completar saldo pagando menos por milheiro |
| ✈️ | **Passagens em milhas** | Resgates LATAM Pass em promoção, para qualquer destino | Usar bem as milhas acumuladas |
| 🎁 | **Ganhar milhas LATAM Pass** | Bônus de cartão e transferências de outros parceiros (Premmia, bancos) | Acumular milhas além da Livelo |
| 🎁 | **Ganhar pontos Livelo** | Outras promoções de acúmulo Livelo (cartões, parceiros, pontos em dobro). Fica por último, como rede de segurança | Não perder nenhum jeito de acumular |
| 🏨 | **Hospedagem** | Reservas que dão pontos Livelo | Acumular pontos na estadia |
| 🛒 | **Shopping Livelo** | **Amazon, Mercado Livre, Uber e Localiza** pagando pontos | Ganhar mais em compras que você já faz |

A ordem da tabela é a **prioridade**: se um post se encaixa em mais de uma categoria, ele entra na primeira.

> [!TIP]
> Quer mudar lojas ou palavras-chave? Tudo fica em um único arquivo:
> [`src/domain/services/category_catalog.py`](src/domain/services/category_catalog.py)

### Exemplo de alerta

```text
Assunto: 🔁 3 alerta(s): Livelo dá 100% de bônus na transferência para LATAM Pass

🔁 Transferência bonificada Livelo → LATAM Pass
- Livelo dá 100% de bônus na transferência para LATAM Pass
  https://...
  ⚠️ Você não assina clube Livelo/LATAM Pass: o percentual anunciado costuma ser
     o de assinantes. Confira o bônus para não assinantes antes de transferir.

🏨 Hospedagem que dá pontos Livelo
- Booking dá 10 pontos Livelo por real em reservas
  https://...

🛒 Shopping Livelo — lojas e serviços que você usa
- Uber volta a dar pontos Livelo em corridas
  https://...
```

---

<a id="como-funciona"></a>

## ⚙️ Como funciona

```mermaid
flowchart LR
    A[⏰ EventBridge Scheduler<br/>a cada 2h, 06h–22h] --> B[λ Lambda<br/>promotion_monitor]
    B --> C[📰 RSS dos blogs<br/>Melhores Destinos<br/>Passageiro de Primeira]
    C --> D{🧠 Classificação<br/>por categoria}
    D -->|irrelevante| X[🗑️ descarta]
    D -->|relevante| E[(🗄️ DynamoDB<br/>já foi avisado?)]
    E -->|sim| X
    E -->|não| F[📧 Amazon SES]
    F --> G[📬 Seu e-mail]
    D -->|todas as relevantes| P[🪣 S3 index.html]
    P --> Q[🌐 CloudFront HTTPS<br/>página de promoções]
```

1. **EventBridge Scheduler** dispara a Lambda a cada 2 horas, só das 06h às 22h (horário de Manaus)
2. A Lambda lê o **RSS** dos blogs de milhas (só fontes públicas)
3. Cada post é **classificado** pelas regras de domínio (categoria + bônus mínimo)
4. O **DynamoDB** guarda o que já foi avisado por 30 dias, então você nunca recebe o mesmo alerta duas vezes
5. Se houver novidade, o **SES** envia um e-mail agrupado por categoria
6. A cada execução, a Lambda grava no **S3** uma página com **todas** as promoções relevantes do momento, servida em HTTPS pelo **CloudFront** (dá pra abrir de qualquer lugar, inclusive do celular)

---

<a id="arquitetura"></a>

## 🏛️ Arquitetura

O projeto segue **Clean Architecture** com conceitos de **DDD**. As dependências apontam sempre para dentro:

```mermaid
flowchart LR
    E[🚪 entrypoints] --> I[🔌 infra] --> A[⚙️ application] --> D[💎 domain]
    E --> A
    E --> D
    I --> D
```

| Camada | Responsabilidade | Exemplos |
|---|---|---|
| 💎 **domain** | Regras de negócio puras, sem tecnologia | `Promotion`, `Category`, `classify()`, catálogo de categorias |
| ⚙️ **application** | Orquestra o domínio para cumprir um objetivo | `MonitorPromotions`, portas (`Notifier`...), DTO `MonitorResult` |
| 🔌 **infra** | Adaptadores que falam com o mundo externo | `RssClient`, `DynamoDbSeenPromotions`, `SesNotifier` |
| 🚪 **entrypoints** | Porta de entrada: lê configuração e monta tudo | Handler da Lambda |

> [!IMPORTANT]
> Duas regras são verificadas automaticamente pelos testes:
> - `tests/test_architecture.py` falha se uma camada interna importar uma externa
> - `tests/test_code_style.py` falha se algum import não estiver no topo do arquivo

<details>
<summary><b>📁 Estrutura completa de pastas</b></summary>

```
radar-milhas/
├── src/
│   ├── domain/                          # 💎 regras de negócio puras
│   │   ├── entities/promotion.py
│   │   ├── value_objects/category.py
│   │   └── services/
│   │       ├── category_catalog.py      # categorias e palavras-chave
│   │       └── promotion_classifier.py  # classificar e agrupar
│   ├── application/                     # ⚙️ casos de uso
│   │   ├── ports/                       # contratos das dependências externas
│   │   ├── use_cases/monitor_promotions.py
│   │   └── dtos/monitor_result.py
│   ├── infra/                           # 🔌 adaptadores
│   │   ├── feeds/rss_client.py
│   │   ├── aws/dynamodb_seen_promotions.py
│   │   ├── aws/ses_notifier.py
│   │   ├── formatters/alert_formatter.py
│   │   └── local/in_memory.py           # versões sem AWS (DRY_RUN e testes)
│   ├── entrypoints/                     # 🚪 composition root
│   │   └── lambdas/promotion_monitor/handler.py
│   └── requirements.txt
├── tests/                               # 🧪 espelho de src/ + testes de arquitetura e estilo
├── terraform/                           # ☁️ infraestrutura AWS
├── docs/adr/                            # 📝 decisões de arquitetura (ADRs)
├── .claude/                             # 🤖 settings e skills do Claude Code
├── .githooks/pre-commit                 # 🔒 verificação de segredos
├── CLAUDE.md                            # regras e propósito de cada pasta
└── README.md
```

O propósito detalhado de cada pasta está no [`CLAUDE.md`](CLAUDE.md). As decisões de arquitetura e o motivo de cada uma estão nas [ADRs](docs/adr/README.md).

</details>

---

<a id="comecando"></a>

## 🚀 Começando

### Pré-requisitos

| Ferramenta | Versão | Para quê |
|---|---|---|
| Python | 3.12+ | Rodar e testar o código |
| Terraform | 1.10+ | Criar a infraestrutura |
| AWS CLI | 2.x | Credenciais da sua conta AWS |
| Git | — | Versionamento e pre-commit |
| Claude Code | opcional | Verificação inteligente de segredos no commit |

Confira se a AWS CLI está configurada:

```powershell
aws sts get-caller-identity --profile default   # deve mostrar o ID da sua conta
```

### 1️⃣ Preparar o ambiente

```powershell
git config core.hooksPath .githooks      # ativa o pre-commit
python -m venv .venv
.venv\Scripts\activate                   # Linux/Mac: source .venv/bin/activate
pip install -r src\requirements.txt
```

### 2️⃣ Rodar os testes

```powershell
$env:PYTHONPATH="src"; python -m unittest discover -s tests -t . -v
```

<details>
<summary>Linux / Mac</summary>

```bash
PYTHONPATH=src python -m unittest discover -s tests -t . -v
```

</details>

### 3️⃣ Testar localmente, sem AWS

O modo `DRY_RUN` lê os feeds de verdade, mas guarda tudo em memória, **imprime o e-mail no terminal** e grava uma **prévia da página** na pasta temporária (o caminho aparece no terminal; mude com `PAGE_FILE`), sem gastar nada na AWS:

```powershell
cd src
$env:DRY_RUN="1"; python -m entrypoints.lambdas.promotion_monitor.handler
```

### 4️⃣ Subir na AWS

```powershell
cd terraform
copy terraform.tfvars.example terraform.tfvars   # preencha com seu e-mail
terraform init
terraform plan
terraform apply
```

> [!WARNING]
> Depois do `apply`, a AWS envia um e-mail **"Email Address Verification Request"**. **Clique no link**, senão o SES não consegue enviar os alertas.

### 5️⃣ Rodar uma vez na hora

```powershell
aws lambda invoke --function-name radar-milhas-promotion-monitor --region us-east-1 --profile default out.json
type out.json
```

A resposta mostra quantos posts foram lidos, quantos eram relevantes, quantos eram novos e se a página foi atualizada:

```json
{"read": 40, "relevant": 3, "new": 3, "by_category": {"transfer": 1, "hotels": 1, "shopping": 1, ...}, "page_published": true}
```

### 6️⃣ Abrir a página de promoções

```powershell
terraform -chdir=terraform output page_url
```

> [!NOTE]
> Na primeira vez, o CloudFront leva alguns minutos para ficar no ar, e a página só existe depois da primeira execução da Lambda (rode o passo 5). Depois disso, ela é atualizada a cada execução, com cache de 5 minutos.

---

<a id="configuracao"></a>

## 🛠️ Configuração

Tudo é definido em `terraform/terraform.tfvars` (esse arquivo **não vai pro Git**):

| Variável | Padrão | Descrição |
|---|---|---|
| `email_from` | — | Remetente que aparece no "De:". Precisa ser verificado no SES |
| `email_to` | — | Quem recebe o alerta. Aceita vários, separados por vírgula |
| `min_bonus` | `100` | Bônus mínimo (%) de transferência para alertar |
| `club_member` | `false` | Mude para `true` quando assinar Clube Livelo/LATAM Pass |
| `email_from_name` | `Radar de Milhas` | Nome do remetente exibido na caixa de entrada |
| `schedule` | `cron(0 6-22/2 * * ? *)` | Quando rodar (cron no fuso de `schedule_timezone`) |
| `schedule_timezone` | `America/Manaus` | Fuso horário do agendamento |
| `region` | `us-east-1` | Região AWS (Norte da Virgínia) |
| `aws_profile` | `default` | Perfil da AWS CLI usado para autenticar (`~/.aws/credentials`) |
| `log_retention_days` | `14` | Por quantos dias guardar os logs |
| `page_price_class` | `PriceClass_All` | Classe de preço do CloudFront da página. `PriceClass_All` inclui o ponto de presença de São Paulo |

```hcl
# terraform.tfvars
aws_profile = "default"
email_from  = "seu-email@gmail.com"
email_to    = "seu-email@gmail.com"
min_bonus   = 100
club_member = false
```

> [!TIP]
> Pra uso pessoal, use **o mesmo e-mail** em `email_from` e `email_to`: assim você só precisa verificar um endereço.

> [!NOTE]
> **Perfil da AWS:** por padrão o Terraform usa o perfil `default` da AWS CLI. Se você tem mais de um perfil (ex.: um de estudos e um pessoal), escolha qual usar no `terraform.tfvars` ou por variável de ambiente, sem editar arquivo:
>
> ```powershell
> $env:TF_VAR_aws_profile="pessoal"; terraform plan
> ```
>
> Para ver os perfis configurados: `aws configure list-profiles`

---

<a id="como-o-email-e-enviado"></a>

## 📧 Como o e-mail é enviado

```mermaid
sequenceDiagram
    participant L as λ Lambda
    participant S as Amazon SES
    participant G as 📬 Gmail
    L->>S: send_email (De: seu-email@gmail.com)
    Note over S: confere se o remetente<br/>foi verificado
    S->>G: entrega pelos servidores da Amazon
```

- **Quem envia de verdade** são os servidores da Amazon (SES), não o seu Gmail
- O `email_from` é só o endereço que **aparece** como remetente. O projeto nunca usa sua senha
- O SES aceita porque você provou, pelo link de verificação, que o endereço é seu

**Modo sandbox:** toda conta AWS nova começa nele. Envia só para e-mails verificados, até 200 por dia, o que basta pra uso pessoal.

**Primeiro e-mail no spam?** É normal. O Gmail vê um remetente `@gmail.com` saindo de um servidor da Amazon e pode mostrar *"via amazonses.com"*. Marque como **"não é spam"** e os próximos chegam na caixa de entrada. A solução definitiva é um domínio próprio com DKIM (está no roadmap).

---

<a id="desenvolvimento"></a>

## 🧑‍💻 Desenvolvimento

### Convenções

| Regra | Detalhe |
|---|---|
| 🌐 **Idioma** | Código em **inglês**. Documentação, regras e textos para o usuário em **pt-BR** |
| 🏛️ **Camadas** | Dependências só para dentro. Regra de negócio sempre em `domain` |
| 📦 **Imports** | Sempre no topo: `__future__` → stdlib → externas → projeto |
| 🧪 **Testes** | Toda mudança em `src/` tem teste no caminho equivalente em `tests/` |
| 🔐 **Segredos** | Nunca commitar `.tfstate`, `.tfvars` ou credenciais |

Detalhes completos no [`CLAUDE.md`](CLAUDE.md).

### 🔒 Pre-commit com Claude Code

Antes de cada commit, o hook roda a skill **`guardiao-de-segredos`**, que procura credenciais AWS, tokens, chaves privadas, `.tfstate`, `.tfvars` e dados pessoais no que está em stage.

| Situação | Comportamento |
|---|---|
| Claude Code instalado | Análise inteligente com a skill → `APROVADO` ou `BLOQUEADO` |
| Claude Code ausente | Verificação básica por regex |
| Emergência | `git commit --no-verify` (por sua conta e risco) |

### 🤖 Skills do Claude Code

| Skill | Para quê |
|---|---|
| `/guardiao-de-segredos` | Verifica informações sensíveis no commit. Roda no pre-commit |
| `/revisao-de-codigo` | Revisão com foco em vulnerabilidades, boas práticas e Clean Architecture |

---

<a id="custo"></a>

## 💰 Custo

Roda dentro do **free tier da AWS**:

| Serviço | Uso mensal aproximado | Free tier |
|---|---|---|
| Lambda | ~270 execuções | 1 milhão/mês |
| DynamoDB | poucas centenas de gravações | 25 GB + on-demand barato |
| SES | alguns e-mails por dia | centavos por mil e-mails |
| EventBridge Scheduler | ~270 invocações | 14 milhões/mês |
| CloudWatch Logs | poucos MB | 5 GB/mês |
| S3 (página) | 1 arquivo de poucos KB, ~270 gravações | 5 GB + 2 mil PUTs/mês (12 meses) |
| CloudFront (página) | alguns acessos por dia | 1 TB + 10 milhões de requisições/mês sempre grátis |

---

<a id="roadmap"></a>

## 🗺️ Roadmap

- [x] MVP: RSS → filtro → e-mail
- [x] Categorias: transferência, compra de pontos, passagens, hotéis, shopping
- [x] Clean Architecture + DDD com testes de arquitetura e estilo
- [x] Pre-commit com verificação de segredos via Claude Code
- [x] Página web com as promoções atuais (S3 + CloudFront)
- [ ] Ajustar filtros com base nos alertas reais
- [ ] Backend S3 para o state do Terraform
- [ ] GitHub Actions com OIDC (plan no PR, apply no merge)
- [ ] Domínio próprio com DKIM (fim do "via amazonses.com")
- [ ] Avaliar classificação de promoções com LLM, só se fizer falta

---

<a id="faq"></a>

## ❓ FAQ

<details>
<summary><b>Preciso configurar algo no console da AWS?</b></summary>

Não. O Terraform cadastra o e-mail no SES automaticamente. Você só precisa clicar no link de verificação que chega no seu e-mail. Pra conferir: **Amazon SES → Identities** (região **us-east-1 / Norte da Virgínia**), status **Verified**.
</details>

<details>
<summary><b>Rodei e não chegou e-mail. E agora?</b></summary>

1. Confira se clicou no link de verificação do SES
2. Olhe a pasta de spam
3. Veja o `out.json` do `aws lambda invoke`: se `new` for `0`, não havia promoção nova naquele momento
4. Veja os logs no CloudWatch: `/aws/lambda/radar-milhas-promotion-monitor`
</details>

<details>
<summary><b>Por que RSS e não acessar direto o site da Livelo/LATAM?</b></summary>

Automatizar acesso aos sites deles pode violar os termos de uso e quebra a cada mudança de layout. Os blogs de milhas já publicam as promoções em RSS, um formato público e feito para ser lido por programas.
</details>

<details>
<summary><b>Assinei um clube. O que muda?</b></summary>

Mude `club_member = true` no `terraform.tfvars` e rode `terraform apply`. O aviso sobre o bônus de não assinantes some do e-mail.
</details>

<details>
<summary><b>Como adiciono uma loja ou palavra-chave?</b></summary>

Edite `src/domain/services/category_catalog.py`, adicione um teste em `tests/domain/services/test_promotion_classifier.py`, rode os testes e depois `terraform apply`.
</details>

---

<div align="center">

Feito para economizar em viagens ✈️ e estudar AWS, Terraform e Clean Architecture ☁️

</div>
