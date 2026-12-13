# 💰 Expense Tracker

A menu-driven **Python** program to record, manage and analyse daily expenses.
Built as the **Final Project of the Week 6 Python Internship**.

---

## 📖 Project Description

The Expense Tracker helps a user keep track of where their money goes. The user can add
expenses, search and edit them, see how much is spent in each category, check a monthly
report against a budget, and save everything permanently in a file. The program checks
every input, so it does not crash when something wrong is typed.

---

## ✨ Features

- ➕ **Add** a one-time or recurring expense (rent, bill, subscription)
- 📋 **View** all expenses in a neat table, newest first
- 🔍 **Search** by title, category or date
- ✏️ **Update** any expense (press Enter to keep old values)
- 🗑️ **Delete** an expense with a confirmation question
- 📊 **Category summary** with percentages and a small bar chart
- 📅 **Monthly report** with a budget warning
- 🎯 **Set a monthly budget**
- 💾 **Permanent storage** in a JSON file (data is kept after closing the program)
- 📄 **Export a full report** to a text file
- 🛡️ **Input validation** for titles, amounts, dates and menu choices

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Programming language |
| `json` | Saving and loading expenses |
| `os` | File and folder paths |
| `re` | Checking text patterns (titles, months) |
| `datetime` | Dates and today's date |
| `abc` | Abstract base class |
| Git and GitHub | Version control and hosting |
| VS Code | Code editor |

---

## 🐍 Python Concepts Used

| Concept | Where it is used |
|---|---|
| Variables and data types | Amounts (float), titles (str), IDs (int) |
| Input and output | `input()` and `print()` in every menu option |
| Operators and type casting | Totals, percentages, `float()`, `int()` |
| Conditional statements | `if / elif / else` in the menu and budget check |
| Loops | `while True` menu and input checking, `for` loops |
| Functions | `get_valid_amount()`, `format_table()` and more |
| Data structures | List (expenses), tuple (categories), set (months), dictionary (totals) |
| File handling | Reading and writing `expenses.json` and `report.txt` |
| Exception handling | `try / except` for wrong numbers, dates and file errors |
| Python libraries | `json`, `os`, `re`, `datetime`, `abc` |
| Classes and objects | `Expense`, `RecurringExpense`, `ExpenseManager` |
| Constructors | `__init__` methods |
| Inheritance | `Expense` and `RecurringExpense` inherit from `BaseExpense` |
| Polymorphism | `get_details()` and `get_type_label()` behave differently in child classes |
| Encapsulation | Private `__amount`, `__expenses` and `__budget` |
| Abstraction | `BaseExpense` is an abstract class with an abstract method |
| Git and GitHub | Project uploaded using `init`, `add`, `commit` and `push` |

---

## 📁 Project Structure

```
Expense-tracker/
│
├── main.py             # Complete program
├── README.md           # Project documentation
├── requirements.txt    # Dependencies (none needed)
├── .gitignore          # Files Git should ignore
├── data/
│   └── expenses.json   # Saved expenses (created automatically)
└── screenshots/        # Output screenshots
```

---

## ⚙️ Installation and Setup

1. **Install Python 3.8 or higher** from [python.org](https://www.python.org/downloads/).
   Check it with:
   ```
   python --version
   ```
2. **Download the project:**
   ```
   git clone https://github.com/anjali2613k/Expense-tracker.git
   cd Expense-tracker
   ```
3. **No extra packages are needed.** The project uses only the Python standard library.

---

## ▶️ How to Run the Project

```
python main.py
```

Then type the number of the option you want:

| Option | Action |
|---|---|
| 1 | Add expense |
| 2 | View all expenses |
| 3 | Search expenses |
| 4 | Update expense |
| 5 | Delete expense |
| 6 | Category summary |
| 7 | Monthly report and budget check |
| 8 | Set monthly budget |
| 9 | Export report to file |
| 0 | Exit |

**Sample output of "View all expenses":**

```
------------------------------------------------------------------------------
ID   Date        Title                 Category       Amount (Rs.)  Type
------------------------------------------------------------------------------
2    2026-12-05  Internet Bill         Bills                599.00  Monthly
1    2026-12-01  Lunch                 Food                 150.00  One-time
------------------------------------------------------------------------------
TOTAL                                                       749.00
```

---

## 🖼️ Screenshots

### Main Menu and View All Expenses
![Menu and view all](screenshots/01_menu_view_all.png)

### Adding an Expense (with input validation)
![Add expense](screenshots/02_add_expense.png)

### Search and Permanent Data Saving
![Search and saved data](screenshots/03_search_saved.png)

### Category Summary and Monthly Report
![Reports](screenshots/04_reports.png)

---
## 🚀 Future Improvements

- Graphical interface using Tkinter
- Charts using Matplotlib
- Export to Excel or CSV
- Login system for multiple users
- Separate budgets for each category
- Reminders for recurring expenses
- Database storage using SQLite

---

## 👩‍💻 Author

**Anjali Kullolli**
GitHub: [@anjali2613k](https://github.com/anjali2613k)