# Expense Manager — Gestor de Despesas Pessoais

Aplicação web desenvolvida com Flask para gerir despesas pessoais, organizar gastos por categorias, acompanhar valores e consultar relatórios financeiros.

Cada utilizador terá a sua própria conta e poderá gerir apenas as suas despesas e categorias.

## Tecnologias

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Werkzeug Security
- SQLite
- Jinja2
- HTML/CSS
- JavaScript
- Chart.js

## Funcionalidades

### Autenticação e utilizadores

- Registar uma conta.
- Iniciar sessão.
- Terminar sessão.
- Proteger rotas com autenticação.
- Armazenar palavras-passe utilizando hashes.
- Garantir que cada utilizador acede apenas aos seus próprios dados.

### Gestão de despesas

- Registar despesas.
- Listar despesas.
- Consultar detalhes de uma despesa.
- Editar despesas.
- Eliminar despesas.
- Associar despesas a categorias.
- Definir métodos de pagamento.

### Gestão de categorias

- Criar categorias.
- Listar categorias.
- Editar categorias.
- Eliminar categorias.
- Associar categorias ao utilizador autenticado.

### Dashboard e relatórios

- Consultar o total de despesas.
- Visualizar despesas recentes.
- Consultar gastos por categoria.
- Filtrar despesas por mês e categoria.
- Visualizar gráficos com Chart.js.
- Exportar despesas para CSV.

## Modelos da Base de Dados

A aplicação terá inicialmente três modelos: `User`, `Category` e `Expense`.

### 1. User

Representa os utilizadores registados na aplicação.

| Campo | Tipo | Descrição |
|---|---|---|
| id | UUID | Chave primária |
| username | String(50) | Nome de utilizador |
| email | String(100) | Email único |
| password_hash | String(255) | Palavra-passe protegida |
| created_at | DateTime | Data de registo |

### 2. Category

Representa as categorias utilizadas para organizar as despesas.

| Campo | Tipo | Descrição |
|---|---|---|
| id | UUID | Chave primária |
| name | String(50) | Nome da categoria |
| description | Text | Descrição opcional |
| user_id | Integer | Chave estrangeira do utilizador |
| created_at | DateTime | Data de criação |

### 3. Expense

Representa cada despesa registada pelo utilizador.

| Campo | Tipo | Descrição |
|---|---|---|
| id | UUID | Chave primária |
| title | String(100) | Título da despesa |
| description | Text | Descrição opcional |
| amount | Float | Valor da despesa |
| date | Date | Data da despesa |
| payment_method | String(30) | Método de pagamento |
| category_id | Integer | Chave estrangeira da categoria |
| user_id | Integer | Chave estrangeira do utilizador |
| created_at | DateTime | Data de registo |

## Relacionamentos entre os modelos

### User e Category

Relacionamento: One-to-Many.

- Um utilizador pode criar várias categorias.
- Cada categoria pertence a um único utilizador.

### User e Expense

Relacionamento: One-to-Many.

- Um utilizador pode registar várias despesas.
- Cada despesa pertence a um único utilizador.

### Category e Expense

Relacionamento: One-to-Many.

- Uma categoria pode possuir várias despesas.
- Cada despesa pertence a uma única categoria.

**Regra importante:** todas as consultas e operações devem respeitar o utilizador autenticado, evitando que um utilizador visualize ou altere dados pertencentes a outro.

## Rotas da Aplicação

### 1. Autenticação

| Método | Rota | Descrição |
|---|---|---|
| GET, POST | `/register` | Registar utilizador |
| GET, POST | `/login` | Iniciar sessão |
| POST | `/logout` | Terminar sessão |

### 2. Dashboard

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Dashboard com resumo financeiro |

### 3. Despesas

| Método | Rota | Descrição |
|---|---|---|
| GET | `/expenses` | Listar despesas |
| GET | `/expenses/create` | Apresentar formulário de criação |
| POST | `/expenses/create` | Registar despesa |
| GET | `/expenses/<int:id>` | Consultar detalhes de uma despesa |
| GET, POST | `/expenses/<int:id>/edit` | Editar despesa |
| POST | `/expenses/<int:id>/delete` | Eliminar despesa |
| GET | `/expenses/filter` | Filtrar despesas por mês e categoria |
| GET | `/expenses/export` | Exportar despesas para CSV |

### 4. Categorias

| Método | Rota | Descrição |
|---|---|---|
| GET | `/categories` | Listar categorias |
| GET, POST | `/categories/create` | Criar categoria |
| GET, POST | `/categories/<int:id>/edit` | Editar categoria |
| POST | `/categories/<int:id>/delete` | Eliminar categoria |

### 5. Relatórios

| Método | Rota | Descrição |
|---|---|---|
| GET | `/reports` | Consultar relatórios de despesas |

## Proteção das Rotas

As seguintes áreas devem estar disponíveis apenas para utilizadores autenticados:

- Dashboard.
- Gestão de despesas.
- Gestão de categorias.
- Relatórios.
- Filtros.
- Exportação CSV.

Será utilizado o decorador `@login_required` do Flask-Login.

As operações sobre despesas e categorias também devem verificar se os registos pertencem ao utilizador autenticado.

## Estrutura de Pastas

```text
expense-manager/
│
├── app.py
├── model.py
├── requirements.txt
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   │
│   ├── expenses.html
│   ├── expense_form.html
│   ├── expense_detail.html
│   │
│   ├── categories.html
│   ├── category_form.html
│   │
│   └── reports.html
│
└── static/
    ├── css/
    │   └── style.css
    │
    └── js/
        └── charts.js
```


## Objetivos de Aprendizagem

Com este projeto, pretendo praticar:

- Desenvolvimento web com Flask.
- Autenticação e gestão de sessões.
- Hashing de palavras-passe.
- Proteção de rotas.
- Modelação de dados com SQLAlchemy.
- Relacionamentos entre tabelas.
- Operações CRUD.
- Consultas e agregações SQL.
- Filtros e ordenação de dados.
- Manipulação de datas.
- Criação de gráficos com Chart.js.
- Exportação de dados para CSV.
- Isolamento de dados por utilizador.


**Projeto 05 de 49 — Lista de Projetos para o GitHub**

Desenvolvido com Python e Flask.