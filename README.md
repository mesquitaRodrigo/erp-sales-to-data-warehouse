# Portfolio Data Engineering

Pipeline completa de Engenharia de Dados desenvolvida com PostgreSQL, Python, Parquet, Docker e Metabase.

O projeto simula um ambiente corporativo com uma arquitetura moderna de dados, incluindo:

* ERP Operacional (PostgreSQL)
* Raw Layer (Data Lake)
* Curated Layer (Modelo Dimensional)
* Analytics Layer (Métricas de Negócio)
* Data Quality
* Testes Automatizados
* Dashboard no Metabase

---

## Arquitetura

```text
                 ERP OPERACIONAL
                   PostgreSQL
                        |
                        v
+------------------------------------------------+
|                  RAW LAYER                     |
|              Arquivos Parquet                  |
+------------------------------------------------+
                        |
                        v
+------------------------------------------------+
|                CURATED LAYER                   |
|             Modelo Dimensional                 |
|                                                |
|  dim_cliente                                   |
|  dim_produto                                   |
|  dim_data                                      |
|  fato_vendas                                   |
+------------------------------------------------+
                        |
                        v
+------------------------------------------------+
|               ANALYTICS LAYER                  |
|                                                |
| Receita Total                                  |
| Receita por Cliente                            |
| Receita por Produto                            |
| Receita por Cidade                             |
| Ticket Médio                                   |
| Produto Mais Vendido                           |
| Top Clientes                                   |
| Top Produtos                                   |
| Receita Mensal                                 |
| Ticket Mediana                               |
| Receita Diária                               |
| Concentração por Produto                     |
+------------------------------------------------+
                        |
                        v
+------------------------------------------------+
|                  METABASE                      |
|             Dashboards e KPIs                  |
+------------------------------------------------+
```

---

## Tecnologias Utilizadas

* Python 3
* PostgreSQL
* Pandas
* PyArrow
* SQLAlchemy
* Docker
* Docker Compose
* Metabase
* Parquet

---

## Modelo Operacional (ERP)

### clientes

| Campo      | Tipo    |
| ---------- | ------- |
| id_cliente | INT     |
| nome       | VARCHAR |
| cidade     | VARCHAR |

### produtos

| Campo      | Tipo    |
| ---------- | ------- |
| id_produto | INT     |
| nome       | VARCHAR |
| categoria  | VARCHAR |
| preco      | NUMERIC |

### pedidos

| Campo       | Tipo |
| ----------- | ---- |
| id_pedido   | INT  |
| id_cliente  | INT  |
| data_pedido | DATE |

### itens_pedido

| Campo          | Tipo    |
| -------------- | ------- |
| id_item        | INT     |
| id_pedido      | INT     |
| id_produto     | INT     |
| quantidade     | INT     |
| preco_unitario | NUMERIC |

---

## Estrutura do Projeto

```text
erp-sales-to-data-warehouse/

├── analytics/
│   └── run_analytics.py
│
├── config/
│   └── settings.py
│
├── data/
│   ├── raw/
│   ├── curated/
│   └── analytics/
│
├── docs/
│
├── etl/
│   ├── extract/
│   ├── transform/
│   ├── load/
│   └── quality/
│
├── sql/
│
├── tests/
│
├── run_pipeline.py
├── test_project.py
└── README.md
```

---

## Camadas do Pipeline

### 1. ERP Layer

Fonte operacional dos dados.

Tabelas:

* clientes
* produtos
* pedidos
* itens_pedido

---

### 2. Raw Layer

Extração direta do ERP para arquivos Parquet.

Arquivos:

* clientes.parquet
* produtos.parquet
* pedidos.parquet
* itens_pedido.parquet

---

### 3. Curated Layer

Modelo dimensional criado para análises.

Dimensões:

* dim_cliente
* dim_produto
* dim_data

Fato:

* fato_vendas

---

### 4. Analytics Layer

Métricas consolidadas para consumo analítico.

Tabelas:

* receita_total
* receita_por_cliente
* receita_por_produto
* receita_por_cidade
* ticket_medio
* ticket_mediana
* produto_mais_vendido
* top_clientes
* top_produtos
* receita_mensal
* receita_diaria
* concentracao_produto

---

## Data Quality

Validações implementadas:

### Raw Layer

* Campos obrigatórios
* Valores nulos
* Valores negativos
* Integridade básica

### Curated Layer

* Integridade dimensional
* Validação da fato
* Chaves obrigatórias

### Regras de Negócio

* Todo pedido possui itens
* Todo item possui produto válido
* Todo pedido possui cliente válido

Resultado:

```text
Total de Validações: 29
Validações Aprovadas: 29
Taxa de Sucesso: 100%
```

---

## Testes Automatizados

Testes com pytest, em `tests/`, baseados em regras e não em contagens
fixas. Eles usam dados sintéticos em diretório temporário e não
precisam de PostgreSQL:

```bash
python -m pytest tests/ -v
```

O que eles validam:

* Curated Layer: `valor_total = quantidade * preco_unitario`,
  chaves estrangeiras, chave primária `(id_pedido, id_produto)` única
  e exclusão de itens órfãos
* SQL de transformação (`sql/transform/`): mesmo modelo canônico
  da implementação em Python
* Analytics SQL: receita total, ticket médio e ticket mediana por
  pedido (não por item), receita por cliente/produto, receita diária
  e concentração de produtos
* `config/settings.py`: sem senha padrão, erro claro sem
  `DB_USER`/`DB_PASSWORD` e aceite de `DATABASE_URL`

O script antigo `test_project.py` continua no repositório como
checagem de integração manual: ele precisa do PostgreSQL no ar e
da pipeline já executada, porque verifica arquivos e tabelas reais.

---

## Executando o Projeto

### Clonar

```bash
git clone https://github.com/mesquitaRodrigo/erp-sales-to-data-warehouse.git

cd erp-sales-to-data-warehouse
```

### Configurar credenciais

```bash
cp .env.example .env
# Edite .env e preencha as variáveis.
```

- Escolha uma senha forte para `DB_PASSWORD` e use a **mesma senha** em `POSTGRES_PASSWORD` (é o mesmo banco).
- Escolha uma senha para `AIRFLOW_ADMIN_PASSWORD` (login do Airflow).
- Gere as duas chaves do Airflow, uma para cada variável, com `openssl rand -base64 32` e cole em `AIRFLOW_FERNET_KEY` e `AIRFLOW_WEBSERVER_SECRET_KEY`.

Nunca commite o `.env`. Não há senha padrão no projeto.

### Subir a stack com Docker

Um só comando sobe Postgres, Airflow e Metabase:

```bash
docker compose up -d
```

- Postgres na porta 5434
- Airflow na porta 8080
- Metabase na porta 3000

Para parar tudo:

```bash
docker compose down
```

### Instalar dependências

```bash
pip install -r requirements.txt
```

### Executar pipeline

```bash
python3 run_pipeline.py
```

Os arquivos Parquet em `data/raw`, `data/curated` e `data/analytics`
são gerados por essa execução e não ficam versionados no Git
(estão no `.gitignore`). Depois de clonar o repositório, rode a
pipeline antes dos testes.

### Executar testes

```bash
python -m pytest tests/ -v
```

Para a checagem de integração manual (PostgreSQL no ar e pipeline
já executada):

```bash
python3 test_project.py
```

### Executar Data Quality

```bash
python3 etl/quality/data_quality.py
```

---

## Dashboard Metabase

KPIs implementados:

### Receita Total

```text
R$ 49.070
```

### Ticket Médio

```text
R$ 2.453,50
```

Além de:

* Receita por Cliente
* Receita por Cidade
* Receita Mensal
* Produtos Mais Vendidos
* Top Clientes
* Top Produtos

---

## Resultados

### Dados Operacionais

| Entidade     | Registros |
| ------------ | --------- |
| Clientes     | 10        |
| Produtos     | 10        |
| Pedidos      | 20        |
| Itens Pedido | 46        |

### Modelo Dimensional

| Tabela      | Registros |
| ----------- | --------- |
| dim_cliente | 10        |
| dim_produto | 10        |
| dim_data    | 20        |
| fato_vendas | 46        |

---

## Próximos Passos

* Orquestração com Apache Airflow
* Data Warehouse incremental
* Particionamento de dados
* Docker Compose completo
* CI/CD com GitHub Actions
* Deploy em ambiente cloud
* Monitoramento de pipelines

---

## Segurança

* Não há senha padrão: `DB_USER` e `DB_PASSWORD` são obrigatórios por variável de ambiente, ou use `DATABASE_URL`.
* Copie `.env.example` para `.env` e escolha uma senha forte. O `.env` já está no `.gitignore`.
* A senha padrão antiga foi removida do código, mas continua visível no histórico do Git. Não a reutilize em nenhum lugar. Se ela foi usada fora deste projeto de exemplo, troque-a onde foi usada.
* No CI, o Postgres é um container efêmero com autenticação `trust`, sem senha, destruído ao fim da execução.

## Autor

Rodrigo Mesquita

Projeto desenvolvido para demonstrar competências em:

* Engenharia de Dados
* Modelagem Dimensional
* ETL
* Data Quality
* Analytics Engineering
* PostgreSQL
* Python
* Docker
* Metabase
