from flask import Flask, render_template, request, redirect, flash
from database import create_table
from database import create_table, get_connection
from datetime import datetime
import os


app = Flask(__name__)
app.secret_key = ("SECRET_KEY", "dev-only-change-me")
DEMO_MODE = os.getenv("DEMO_MODE","").lower() =="true"

# Create the database table
create_table()


@app.route("/")
def home():
    connection = get_connection()

    # Get all expenses for dashboard statistics
    all_expenses = connection.execute(
        "SELECT * FROM expenses"
    ).fetchall()

    total_spending = sum(
        expense["amount"] for expense in all_expenses
    )

    # Calculate spending by month
    monthly_totals = {}

    for expense in all_expenses:
        month = expense["date"][:7]
        amount = expense["amount"]

        if month in monthly_totals:
            monthly_totals[month] += amount
        else:
            monthly_totals[month] = amount

    monthly_totals = dict(sorted(monthly_totals.items()))
    current_month = datetime.now().strftime("%Y-%m")

    monthly_spending = sum(
        expense["amount"]
        for expense in all_expenses
        if expense["date"].startswith(current_month)
    )

    transaction_count = len(all_expenses)

    # Calculate spending by category
    category_totals = {}

    for expense in all_expenses:
        category = expense["category"]
        amount = expense["amount"]

        if category in category_totals:
            category_totals[category] += amount
        else:
            category_totals[category] = amount
       

    # Read filter values from the form
    category = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")
    min_amount = request.args.get("min_amount", "")
    max_amount = request.args.get("max_amount", "")

    conditions = []
    parameters = []

    if category:
        conditions.append("category LIKE ?")
        parameters.append(f"%{category}%")

    if start_date:
        conditions.append("date >= ?")
        parameters.append(start_date)

    if end_date:
        conditions.append("date <= ?")
        parameters.append(end_date)

    if min_amount:
        conditions.append("amount >= ?")
        parameters.append(float(min_amount))

    if max_amount:
        conditions.append("amount <= ?")
        parameters.append(float(max_amount))

    # Build the filtered expense query
    query = "SELECT * FROM expenses"

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY date DESC, id DESC"

    expenses = connection.execute(
        query, parameters
    ).fetchall()

    connection.close()
    

    return render_template(
        "index.html",
        expenses=expenses,
        total_spending=total_spending,
        monthly_spending=monthly_spending,
        transaction_count=transaction_count,
        category_totals=category_totals,
        monthly_totals=monthly_totals,
        demo_mode=DEMO_MODE
    )


@app.route("/add", methods=["POST"])
def add_expense():
    if DEMO_MODE:
        return "This is a read-only demo.", 403

    amount = request.form.get("amount")
    category = request.form.get("category")
    date = request.form.get("date")

    if not amount or not category or not date:
        return "Please fill in all fields.", 400

    try:
        amount = float(amount)

        if amount <= 0:
            return "Amount must be greater than zero.", 400

        connection = get_connection()

        connection.execute(
            "INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)",
            (amount, category, date)
        )

        connection.commit()
        connection.close()
        flash("Expense added successfully!","success")
        return redirect("/")

    except ValueError:
        return "Please enter a valid amount.", 400


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    if DEMO_MODE:
        return "This is a read-only demo.", 403

    connection = get_connection()

    connection.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    connection.commit()
    connection.close()
    flash("Expense deleted successfully!","success")
    return redirect("/")

@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    if DEMO_MODE:
        return "This is a read-only demo.", 403

    connection = get_connection()

    if request.method == "POST":
        amount = request.form.get("amount")
        category = request.form.get("category")
        date = request.form.get("date")

        if not amount or not category or not date:
            connection.close()
            return "Please fill in all fields.", 400

        try:
            amount = float(amount)

            if amount <= 0:
                connection.close()
                return "Amount must be greater than zero.", 400

            connection.execute(
                "UPDATE expenses SET amount = ?, category = ?, date = ? WHERE id = ?",
                (amount, category, date, expense_id)
            )

            connection.commit()
            connection.close()
            flash("Expense updated successfully!","success")
            return redirect("/")

        except ValueError:
            connection.close()
            return "Please enter a valid amount.", 400

    expense = connection.execute(
        "SELECT * FROM expenses WHERE id = ?",
        (expense_id,)
    ).fetchone()

    connection.close()

    if expense is None:
        return "Expense not found.", 404

    return render_template("edit.html", expense=expense)   



if __name__ == "__main__":
    app.run(debug=True)