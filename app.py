from flask import Flask, render_template, request, redirect, url_for, flash, Response
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from io import StringIO
import csv, sqlite3

app = Flask(__name__)

app.config['SECRET_KEY'] = 'spendwise-secret-key-change-this'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class User(UserMixin):
    def __init__(self, id, username, email, password):
        self.id = id
        self.username = username
        self.email = email
        self.password = password

@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id = ?", (user_id)
    )

    user_data = cursor.fetchone()
    conn.close()

    if user_data:
        return User(
            user_data[0],
            user_data[1],
            user_data[2],
            user_data[3]
        )

    return None

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect('spendwise.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?", (username, email)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            return render_template(
                'register.html',
                errot="Username or email already exists."
            )

        cursor.execute("""
            INSERT INTO users (username, email, password)
            VALUES (?, ?, ?)""",
            (username, email, hashed_password)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('spendwise.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        )

        user_data = cursor.fetchone()
        conn.close()

        if user_data and check_password_hash(user_data[3], password):
            user = User(
                user_data[0],
                user_data[1],
                user_data[2],
                user_data[3]
            )

            login_user(user)
            return redirect(url_for('home'))

        return render_template('login.html', error="Invalid email or password.")

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

def create_table():
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT
        )
    ''')

    # Add date column to an existing database if needed
    cursor.execute("PRAGMA table_info(expenses)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'expense_date' not in columns:
        cursor.execute(
            "ALTER TABLE expenses ADD COLUMN expense_date TEXT"
        )

    # Add user_id column to existing table
    cursor.execute("PRAGMA table_info(expenses)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'user_id' not in columns:
        cursor.execute(
            "ALTER TABLE expenses ADD COLUMN user_id INTEGER REFERENCES users(id)"
        )

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT null,
            UNIQUE(user_id, month)
        )
    """)

    conn.commit()
    conn.close()

@app.route('/budget', methods=['GET', 'POST'])
@login_required
def budget():
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        month = request.form['month']
        amount = float(request.form['amount'])

        cursor.execute(
            "SELECT id FROM budgets WHERE user_id = ? AND month = ?", (current_user.id, month)
        )
        existing_budget = cursor.fetchone()

        if existing_budget:
            cursor.execute(
                "UPDATE budgets SET amount = ? WHERE user_id = ? AND month = ?", (amount, current_user.id, month)
            )
        else:
            cursor.execute(
                "INSERT INTO budgets (user_id, month, amount) VAlUES (?, ?, ?)", (current_user.id, month, amount)
            )

        conn.commit()
        conn.close()
        return redirect('/budget')

    cursor.execute("""
        SELECT 
        b.month, b.amount,
        COALESCE(SUM(e.amount), 0) 
        FROM budgets b 
        LEFT JOIN expenses e
        ON substr(e.expense_date, 1, 7) = b.month
        AND e.user_id = b.user_id
        WHERE b.user_id = ?
        GROUP BY b.id
        ORDER BY b.month DESC
        """, (current_user.id,)
    )
    all_budgets = cursor.fetchall()

    conn.close()
    return render_template('budget.html', budgets=all_budgets)

@app.route('/')
@login_required
def home():
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    # Calculate total expenses
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_id = ?", (current_user.id,))
    total_expenses = cursor.fetchone()[0]

    # Count total transactions
    cursor.execute("SELECT COUNT(*) FROM expenses WHERE user_id = ?", (current_user.id,))
    total_transactions = cursor.fetchone()[0]

    # Calculate spending by category
    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        WHERE user_id = ?
        GROUP BY category
    """, (current_user.id,))
    category_totals = cursor.fetchall()

    category_labels = [row[0] for row in category_totals]
    category_amounts = [row[1] for row in category_totals]

    conn.close()

    return render_template(
        'index.html',
        total_expenses=total_expenses,
        total_transactions=total_transactions,
        category_totals=category_totals,
        category_labels=category_labels,
        category_amounts=category_amounts
    )

@app.route('/export_expenses')
@login_required
def export_expenses():
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT expense_name, amount, category, expense_date
        FROM expenses
        WHERE user_id = ?
        ORDER BY expense_date DESC
    """, (current_user.id,))

    expenses = cursor.fetchall()
    conn.close()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(['Expense Name', 'Amount', 'Category', 'Date'])
    writer.writerows(expenses)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': 'attachment; filename=my_expenses.csv'
        }
    )

@app.route('/expenses', methods=['GET', 'POST'])
@login_required
def expenses():
    selected_month = request.args.get('month', '')
    if request.method == 'POST':
        expense_name = request.form['expense_name']
        amount = request.form['amount']
        category = request.form['category']
        expense_date = request.form.get('expense_date')

        if not expense_date:
            return "Please select an expense date before submitting.", 400

        conn = sqlite3.connect('spendwise.db')
        cursor = conn.cursor()

        cursor.execute(
            """INSERT INTO expenses
            (expense_name, amount, category, expense_date, user_id)
            VALUES (?, ?, ?, ?, ?)""",
            (expense_name, amount, category, expense_date, current_user.id)
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    if selected_month:
        cursor.execute(
            """SELECT * FROM expenses WHERE expense_date LIKE ? AND user_id = ? ORDER BY expense_date DESC""",
            (selected_month + '%', current_user.id)
        )
    else:
        cursor.execute("""SELECT * FROM expenses WHERE user_id = ? ORDER BY expense_date DESC""", (current_user.id,))

    all_expenses = cursor.fetchall()

    conn.close()
    
    return render_template(
        'expenses.html',
        expenses=all_expenses,
        selected_month=selected_month
    )

@app.route('/edit_expense/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):

    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        expense_name = request.form['expense_name']
        amount = request.form['amount']
        category = request.form['category']
        expense_date = request.form['expense_date']

        cursor.execute("""
            UPDATE expenses
            SET expense_name = ?,
            amount = ?,
            category = ?,
            expense_date = ?
            WHERE id = ? AND user_id = ?
            """, (expense_name, amount, category, expense_date, expense_id, current_user.id)
        )

        conn.commit()
        conn.close()

        return redirect('/expenses')

    cursor.execute(
        "SELECT * FROM expenses WHERE id = ? AND user_id = ?", (expense_id, current_user.id)
    )
    expense = cursor.fetchone()
    conn.close()

    if expense is None:
        return "Expense not found", 404

    return render_template('edit_expense.html', expense=expense)
 
@app.route('/delete_expense/<int:expense_id>', methods=['POST'])
@login_required
def delete_expense(expense_id):
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (expense_id, current_user.id))

    conn.commit()
    conn.close()

    return redirect('/expenses')

if __name__ == '__main__':
    create_table()
    app.run(debug=True)