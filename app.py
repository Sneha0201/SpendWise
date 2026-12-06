from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def create_table():
    conn = sqlite3.connect('spendwise.db')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_name TEXT,
            amount REAL,
            category TEXT
        )
    ''')

    conn.commit()
    conn.close()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/expenses', methods=['GET', 'POST'])
def expenses():
    if request.method == 'POST':
        expense_name = request.form['expense_name']
        amount = request.form['amount']
        category = request.form['category']

        conn = sqlite3.connect('spendwise.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO expenses (expense_name, amount, category) VALUES (?, ?, ?)", (expense_name, amount, category)
        )

        conn.commit()
        conn.close()

    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")
    all_expenses = cursor.fetchall()

    conn.close()
    
    return render_template('expenses.html', expenses=all_expenses)

@app.route('/delete_expenses/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    conn = sqlite3.connect('spendwise.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))

    conn.commit()
    conn.close()

    return redirect('/expenses')

if __name__ == '__main__':
    create_table()
    app.run(debug=True)