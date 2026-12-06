from flask import Flask, render_template, request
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

        print(expense_name, amount, category)
    
    return render_template('expenses.html')

if __name__ == '__main__':
    create_table()
    app.run(debug=True)