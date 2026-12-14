
from model import Base, User, Category, Expense

import csv
from uuid import UUID
from io import StringIO
from decimal import Decimal
from sqlalchemy import func
from datetime import datetime
from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask import Flask, flash, request, render_template, redirect, url_for, jsonify, Response, abort



app = Flask(__name__)
app.config["SECRET_KEY"] = "No5.T1v3m0s#0nd3"
# Configurar LoginManager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login" # Onde o usuario ira se não logar
login_manager.login_message = "Precisa fazer login primero"

engine = create_engine("sqlite:///expenses.db", echo=False)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    return SessionLocal()

@login_manager.user_loader
def loader_user(user_id):
    db = get_db()

    try:
        return db.get(User, UUID(user_id))
    finally:
        db.close()

def build_expense_query(db, user_id, args):
    query = db.query(Expense).filter(Expense.user_id == user_id)

    category_id = args.get("category_id")
    start_date = args.get("start_date")
    end_date = args.get("end_date")

    try:
        if category_id:
            query = query.filter(Expense.category_id == UUID(category_id))
        if start_date:
            query = query.filter(Expense.date >= datetime.strptime(start_date, "%Y-%m-%d").date())
        if end_date:
            query = query.filter(Expense.date <= datetime.strptime(end_date, "%Y-%m-%d").date())
    except ValueError:
        abort(400, "Filtro inválido")

    return query.order_by(Expense.date.desc())


def safe_cell(value):
    # Impede que o Excel execute texto do utilizador como fórmula
    text = str(value or "")
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text

# region - Autenticação
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = request.form
        username = data.get("username").strip()
        email = data.get("email").strip()
        password = data.get("password").strip()
    
        db = get_db()
        try:
            if db.query(User).filter((User.username == username) | (User.email == email)).first():
                flash("Username ou email já existe", "error")
                return redirect(url_for("register"))
            new_user = User(username=username, email=email)
            new_user.set_password(password)
            db.add(new_user)
            db.commit()
            flash("Conta criada! Faz Login", "message")
            return redirect(url_for("login"))
        finally:
            db.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        data = request.form
        email = data.get("email").strip()
        password = data.get("password").strip()

        db = get_db()
        try:
            user = db.query(User).filter(User.email == email).first()
            if not user or not user.check_password(password):
                flash("email ou password incorreto", "error")
                return redirect(url_for("login"))
            login_user(user)
            flash("Login bem sucedido")
            return redirect(url_for("index"))
        finally:
            db.close()
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# region - Dashboard
@app.route("/")
@login_required
def index():
    db = get_db()
    user_id = current_user.id
    try:
        # Total de despesas
        total_expenses = (
            db.query(func.sum(Expense.amount))
            .filter(Expense.user_id == user_id)
            .scalar() or 0
        )
        # Total de categorias
        total_categories = (
            db.query(func.count(Category.id))
            .filter(Category.user_id == user_id)
            .scalar() or 0
        )
        # DESPESAS DO MÊS ATUAL
        today = date.today()
        month_start = today.replace(day=1)
        next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)

        this_month_expenses = (
            db.query(func.sum(Expense.amount))
            .filter(
                Expense.user_id == user_id,
                Expense.date >= month_start,
                Expense.date < next_month
            )
            .scalar() or 0
        )
        # DESPESAS RECENTES
        recent_expenses = (
            db.query(Expense)
            .filter(Expense.user_id == user_id)
            .order_by(Expense.date.desc(), Expense.created_at.desc())
            .limit(5)
            .all()
        )
        # DESPESAS POR CATEGORIA
        expenses_by_category = (
            db.query(
                Category.name,
                func.sum(Expense.amount)
            )
            .join(Expense, Expense.category_id == Category.id)
            .filter(Expense.user_id == user_id)
            .group_by(Category.id, Category.name)
            .all()
        )
        # PREPARAR DADOS
        total_expenses = float(total_expenses)
        this_month_expenses = float(this_month_expenses)
        category_labels = [ item[0] for item in expenses_by_category ]
        category_values = [ float(item[1]) for item in expenses_by_category ]

        return render_template(
            "index.html",
            total_expenses=total_expenses,
            total_categories=total_categories,
            this_month_expenses=this_month_expenses,
            recent_expenses=recent_expenses,
            category_labels=category_labels,
            category_values=category_values
        )
    finally:
        db.close()


# region - Categorias
@app.route("/categories")
@login_required
def categories():
    db = get_db()
    user_id = current_user.id
    try:
        categories = db.query(Category).filter(Category.user_id == user_id).all()
        if not categories:
            categories = None
        return render_template("categories.html", categories=categories)
    finally:
        db.close()

@app.route("/categories/create", methods=["GET", "POST"])
@login_required
def create_category():
    user_id = current_user.id
    if request.method == "POST":
        db = get_db()
        data = request.form
        name = data.get("name").strip()
        description = data.get("description", None).strip()
        try:
            if db.query(Category).filter(Category.user_id == current_user.id, Category.name == name).first():
                flash("Categoria já existe")
                return redirect(url_for("create_category"))

            new_category = Category(name=name, description=description, user_id=current_user.id)
            db.add(new_category)
            db.commit()
            flash("Categoria criada com sucesso")
            return redirect(url_for("categories"))
        finally:
            db.close()
    return render_template("category_form.html")

@app.route("/categories/<uuid:category_id>/edit", methods=["GET", "POST"])
@login_required
def edit_category(category_id: UUID):
    db = get_db()
    user_id = current_user.id
    category = db.query(Category).filter(Category.id == category_id).first()
    try:
        if not category:
            flash("Categoria não encontrada")
            return redirect(url_for("categories"))
        if request.method == "POST":
            # 1 - Localizar a categoria
            category = db.query(Category).filter(Category.id == category_id).first()
            if not category:
                flash("Categoria não encontrada")
                return redirect(url_for("categories"))
            # 2 - Verificar o usuário
            user = db.query(Category).filter(Category.user_id == user_id).first()
            if not user:
                flash("Não tens permição para isso")
                return redirect(url_for("categories"))
            # 3 - Pegar os dados do request
            data = request.form
            name = data.get("name", category.name)
            description = data.get("description", category.description)
            # 4 - Atualizar a categoria
            category.name = name.strip()
            category.description = description.strip()
            db.commit()
            flash("Categoria atualizada com sucesso")
            return redirect(url_for("categories"))
        return render_template("category_form.html", category=category)
    finally:
        db.close()

@app.route("/categories/<uuid:category_id>/delete", methods=["POST"])
@login_required
def delete_category(category_id: UUID):
    db = get_db()
    user_id = current_user.id
    try:
        # 1 - Verificar se a categoria existe
        category = db.query(Category).filter(Category.id == category_id).first()
        if not category:
            flash("Categoria não encontrada")
            return redirect(url_for("categories"))
        # 2 - Ver se o usuário é o criador da categoria
        user = db.query(Category).filter(Category.user_id == user_id).first()
        if not user:
            flash("Não tens permição para isso")
            return redirect(url_for("categories"))
        # 3 - Deletar a categoria
        db.delete(category)
        db.commit()
        flash(f"Categoria {category.name.upper()} eliminada")
        return redirect(url_for("categories"))
    finally:
        db.close()


# region - Despesas
@app.route("/expenses")
@login_required
def expenses():
    db = get_db()
    user_id = current_user.id
    try:
        expenses = db.query(Expense).filter(Expense.user_id == user_id).all()
        if not expenses:
            expenses = None
            flash("Nunhama despesa registrada")
        categories = db.query(Category).filter(Category.user_id == user_id).all()
        if not categories:
            categories = None
        return render_template("expenses.html", expenses=expenses, categories=categories)
    finally:
        db.close()

@app.route("/expenses/create", methods=["GET", "POST"])
@login_required
def create_expenses():
    db = get_db()
    user_id = current_user.id
    try:
        categories = db.query(Category).filter(Category.user_id == user_id).all()
        if request.method == "POST":
            data = request.form
            title = data.get("title").strip()
            description = data.get("description", None).strip()
            amount = data.get("amount")
            expense_date = datetime.strptime(request.form.get("date"),"%Y-%m-%d").date()
            payment_method = data.get("payment_method", "express")
            category_id = data.get("category_id")
            
            new_expense = Expense(
                title=title,
                description=description,
                amount=Decimal(amount),
                date=expense_date,
                payment_method=payment_method,
                user_id=user_id,
                category_id=UUID(category_id)
            )
            db.add(new_expense)
            db.commit()
            flash("Despesa criada com sucesso")
            return redirect(url_for("index"))

        return render_template("expense_form.html", categories=categories)

    finally:
        db.close()

@app.route("/expenses/<uuid:expense_id>")
def detail_expense(expense_id: UUID):
    db = get_db()
    user_id = current_user.id
    try:
        ex = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == user_id).first()
        if not ex:
            flash("Despesa não encontrada")
            return redirect(url_for("expenses"))
        return render_template("expense_detail.html", expense=ex)
    finally:
        db.close()

@app.route("/expenses/<uuid:expense_id>/edit", methods=["GET", "POST"])
def edit_expense(expense_id: UUID):
    db = get_db()
    user_id = current_user.id
    try:
        ex = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == user_id).first()
        categories = db.query(Category).filter(Category.user_id == user_id).all()
        if not ex:
            flash("Despesa não encontrada")
            return redirect(url_for("expenses"))
        if request.method == "POST":
            data = request.form
            ex.title = data.get("title").strip()
            ex.description = data.get("description", None).strip()
            ex.amount = Decimal(data.get("amount"))
            ex.date = datetime.strptime(data.get("date"), "%Y-%m-%d").date()
            ex.payment_method = data.get("payment_method", "express")
            ex.category_id = UUID(data.get("category_id"))
            db.commit()
            flash("Despesa atualizada com sucesso")
            return redirect(url_for("expenses"))
        return render_template("expense_form.html", expense=ex, categories=categories)
    finally:
        db.close()
    
@app.route("/expenses/<uuid:expense_id>/delete", methods=["POST"])
@login_required
def delete_expense(expense_id: UUID):
    db = get_db()
    user_id = current_user.id
    try:
        ex = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == user_id).first()
        if not ex:
            flash("Despesa não encontrada")
            return redirect(url_for("expenses"))
        db.delete(ex)
        db.commit()
        flash("Despesa eliminada com sucesso")
        return redirect(url_for("expenses"))
    finally:
        db.close()

@app.route("/expenses/filter", methods=["GET"])
@login_required
def filter_expenses():
    db = get_db()
    user_id = current_user.id
    try:
        category_id = request.args.get("category_id")
        start_date = request.args.get("start_date")
        end_date = request.args.get("end_date")
        data = request.args

        query = db.query(Expense).filter(Expense.user_id == user_id)

        if category_id:
            query = query.filter(Expense.category_id == UUID(category_id))
        if start_date:
            query = query.filter(Expense.date >= datetime.strptime(start_date, "%Y-%m-%d").date())
        if end_date:
            query = query.filter(Expense.date <= datetime.strptime(end_date, "%Y-%m-%d").date())
        
        categories = db.query(Category).filter(Category.user_id == user_id).all()
        filtered_expenses = query.all()
        return render_template(
    "expenses.html",
        expenses=filtered_expenses,
        categories=categories,
        category_id=category_id,
        start_date=start_date,
        end_date=end_date,
    )
    finally:
        db.close()

@app.route("/expenses/export", methods=["GET"])
@login_required
def export_csv():
    db = get_db()
    try:
        expenses = build_expense_query(db, current_user.id, request.args).all()
        categories = db.query(Category).filter(Category.user_id == current_user.id).all()
        names = {c.id: c.name for c in categories}

        output = StringIO()
        writer = csv.writer(output, delimiter=";")
        writer.writerow(["Data", "Categoria", "Descrição", "Valor"])

        for expense in expenses:
            writer.writerow([
                expense.date.strftime("%d/%m/%Y"),
                safe_cell(names.get(expense.category_id, "Sem categoria")),
                safe_cell(expense.description),
                f"{expense.amount:.2f}".replace(".", ","),
            ])
        flash("Exportação concluída")
        return Response(
            output.getvalue().encode("utf-8-sig"),  # o BOM mantém os acentos no Excel
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=despesas.csv"},
        )
    finally:
        db.close()

# region - Relatórios
@app.route("/reports")
@login_required
def reports():
    db = get_db()
    user_id = current_user.id

    try:
        # INDICADORES
        total_period = (
            db.query(func.sum(Expense.amount))
            .filter(Expense.user_id == user_id)
            .scalar() or 0
        )
        average_expense = (
            db.query(func.avg(Expense.amount))
            .filter(Expense.user_id == user_id)
            .scalar() or 0
        )
        expenses_count = (
            db.query(func.count(Expense.id))
            .filter(Expense.user_id == user_id)
            .scalar() or 0
        )

        # DESPESAS AO LONGO DO TEMPO
        monthly_expenses = (
            db.query(
                func.strftime("%Y-%m", Expense.date),
                func.sum(Expense.amount)
            )
            .filter(Expense.user_id == user_id)
            .group_by(func.strftime("%Y-%m", Expense.date))
            .order_by(func.strftime("%Y-%m", Expense.date))
            .all()
        )
        monthly_labels = [ item[0] for item in monthly_expenses ]
        monthly_values = [ float(item[1]) for item in monthly_expenses ]

        # DESPESAS POR CATEGORIA
        category_expenses = (
            db.query(
                Category.name,
                func.sum(Expense.amount)
            )
            .join(Expense, Expense.category_id == Category.id)
            .filter(Expense.user_id == user_id)
            .group_by(Category.id, Category.name)
            .all()
        )
        category_labels = [ item[0] for item in category_expenses ]
        category_values = [ float(item[1]) for item in category_expenses ]

        return render_template(
            "reports.html",
            total_period=total_period,
            average_expense=average_expense,
            expenses_count=expenses_count,
            monthly_labels=monthly_labels,
            monthly_values=monthly_values,
            category_labels=category_labels,
            category_values=category_values
        )

    finally:
        db.close()


    
    
if __name__ == "__main__":
    app.run(debug=True)