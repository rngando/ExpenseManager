# Gestor de Despesas Pessoais

Uma aplicação web desenvolvida com Flask para gerir despesas pessoais, organizar gastos por categorias e acompanhar a evolução financeira através de relatórios.

## Funcionalidades

- Registo de utilizadores e autenticação.
- Gestão de sessões com Flask-Login.
- CRUD completo de despesas e categorias.
- Dashboard com indicadores financeiros.
- Consulta de despesas recentes.
- Filtros por categoria e intervalo de datas.
- Exportação de despesas para CSV, compatível com Excel.
- Relatórios de despesas mensais e por categoria.
- Isolamento dos dados por utilizador.
- Palavras-passe armazenadas com hash.

## Tecnologias utilizadas

- Python
- Flask
- SQLAlchemy 2.0
- Flask-Login
- SQLite
- HTML5 e CSS3
- Chart.js (para visualizações gráficas, caso integrado nos templates)

## Estrutura do projeto

```text
gestor-despesas/
├── app.py
├── model.py
├── requirements.txt
├── expenses.db
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── index.html
│   ├── categories.html
│   ├── category_form.html
│   ├── expenses.html
│   ├── expense_form.html
│   ├── expense_detail.html
│   └── reports.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── charts.js
```

## Instalação

1. Clonar o repositório:

```bash
git clone https://github.com/rngando/ExpenseManager.git
cd ExpenseManager
```

2. Criar um ambiente virtual:

```bash
python -m venv venv
```

3. Ativar o ambiente virtual:

Linux/macOS:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\\Scripts\\activate
```

4. Instalar as dependências:

```bash
pip install Flask Flask-Login SQLAlchemy
```

5. Executar a aplicação:

```bash
python app.py
```

6. Abrir no navegador:

```text
http://127.0.0.1:5000
```

## Modelos de dados

A aplicação utiliza três modelos principais:

- **User:** armazena os dados dos utilizadores e as credenciais de autenticação.
- **Category:** representa as categorias de despesas associadas a cada utilizador.
- **Expense:** armazena as despesas, incluindo título, descrição, valor, data, método de pagamento e categoria.

As relações entre os modelos são geridas através do SQLAlchemy.

## Objetivo do projeto

Este projeto foi desenvolvido como parte da minha prática de desenvolvimento backend com Python e Flask, com foco em autenticação, operações CRUD, relacionamentos entre tabelas, consultas SQL, filtros e exportação de dados.

---

**Desenvolvido por Ramiro Ngando**