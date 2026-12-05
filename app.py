from flask import Flask, render_template, request

app = Flask(__name__)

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
    app.run(debug=True)