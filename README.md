# SpendWise – Personal Finance & Expense Tracker

SpendWise is a web-based personal finance and expense tracking application developed using Python and Flask. It helps users manage their daily expenses, monitor monthly budgets, and understand their spending habits through a simple and interactive dashboard.

## Features

- **User Authentication:** Secure user registration and login with password hashing.
- **Expense Management:** Add, view, edit, and delete personal expenses.
- **Expense Categorization:** Organize expenses into different categories.
- **Monthly Expense Filtering:** Filter expense records by month.
- **Interactive Dashboard:** View total expenses, transaction count, and category-wise spending.
- **Visual Analytics:** Understand spending patterns through charts.
- **Monthly Budget Management:** Set monthly budgets and track actual spending.
- **Budget Status:** View remaining balance and identify when spending exceeds the budget.
- **CSV Export:** Download expense records as a CSV file for further analysis.
- **User-Specific Records:** Each user can access and manage their own expenses and budgets.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML5 | Web page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive user interface |
| JavaScript | Interactive functionality |
| Chart.js | Data visualization |
| Flask-Login | User authentication |
| Werkzeug | Password hashing |
| Git & GitHub | Version control |

## Project Structure

```text
SpendWise/
│
├── app.py
├── spendwise.db
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── expenses.html
│   ├── login.html
│   ├── register.html
│   ├── edit_expense.html
│   └── budget.html
│
└── README.md
```

## Installation and Setup

Follow these steps to run SpendWise locally.

### 1. Clone the Repository

```bash
git clone https://github.com/Sneha0201/SpendWise.git
```

### 2. Navigate to the Project Folder

```bash
cd SpendWise
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python app.py
```

### 7. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

Register an account and start managing your expenses!

## Database

SpendWise uses SQLite to store user accounts, expense records, and monthly budgets.

Passwords are stored securely using password hashing rather than plain text.

## Future Enhancements

- Monthly and yearly financial reports.
- Advanced spending analytics.
- Savings goals and tracking.
- Recurring expense management.
- Improved data visualization.
- Cloud database integration.

## Author

**Sneha Chaurasia**

B.Tech – Computer Science and Engineering  
Specialization: IoT and Cybersecurity

## GitHub Repository

[SpendWise – Personal Finance & Expense Tracker](https://github.com/Sneha0201/SpendWise)

---

*SpendWise – Track your expenses, manage your budget, and make smarter financial decisions.*