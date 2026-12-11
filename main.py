import json
import os
import re
from abc import ABC, abstractmethod
from datetime import date, datetime

CATEGORIES = ("Food", "Travel", "Bills", "Shopping", "Health", "Entertainment", "Other")
FREQUENCIES = ("Daily", "Weekly", "Monthly", "Yearly")
DEFAULT_BUDGET = 10000.0

BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_FOLDER, "data", "expenses.json")
REPORT_FILE = os.path.join(BASE_FOLDER, "data", "report.txt")



class BaseExpense(ABC):
    """Abstract base class: the general idea of an expense (Abstraction)."""

    def __init__(self, expense_id, title, amount, category, expense_date=None):
        self.expense_id = expense_id
        self.title = title
        self.category = category

        self.expense_date = expense_date if expense_date else date.today().isoformat()
        self.amount = amount          
    @property
    def amount(self):
        return self.__amount

    @amount.setter
    def amount(self, value):
        value = float(value)          
        if value <= 0:
            raise ValueError("Amount must be greater than 0")
        self.__amount = value         

    def get_month(self):
        """Return the month part of the date. Example: 2026-12"""
        return self.expense_date[:7]

    def to_dict(self):
        """Convert the expense into a dictionary so it can be saved in a file."""
        return {
            "type": self.__class__.__name__,
            "expense_id": self.expense_id,
            "title": self.title,
            "amount": self.amount,
            "category": self.category,
            "expense_date": self.expense_date,
        }

    @abstractmethod
    def get_details(self):
        """Every child class MUST write this method."""
        pass


class Expense(BaseExpense):
    """A normal one-time expense (Inheritance: gets features from BaseExpense)."""

    def get_type_label(self):
        return "One-time"

    def get_details(self):
        return (f"ID {self.expense_id} | {self.expense_date} | {self.title} | "
                f"{self.category} | Rs. {self.amount:.2f}")


class RecurringExpense(Expense):
    """An expense that repeats, like rent or an internet bill."""

    TIMES_PER_YEAR = {"Daily": 365, "Weekly": 52, "Monthly": 12, "Yearly": 1}

    def __init__(self, expense_id, title, amount, category,
                 expense_date=None, frequency="Monthly"):
        super().__init__(expense_id, title, amount, category, expense_date) 
        self.frequency = frequency

    def yearly_cost(self):
        return self.amount * self.TIMES_PER_YEAR.get(self.frequency, 1)


    def get_type_label(self):
        return self.frequency

    def get_details(self):
        return (f"[{self.frequency.upper()} RECURRING] " + super().get_details() +
                f" | Yearly cost: Rs. {self.yearly_cost():.2f}")

    def to_dict(self):
        data = super().to_dict()
        data["frequency"] = self.frequency
        return data


def create_expense_from_dict(data):
    """Rebuild an Expense or RecurringExpense object from saved data."""
    if data.get("type") == "RecurringExpense":
        return RecurringExpense(data["expense_id"], data["title"], data["amount"],
                                data["category"], data["expense_date"],
                                data.get("frequency", "Monthly"))
    return Expense(data["expense_id"], data["title"], data["amount"],
                   data["category"], data["expense_date"])


class ExpenseManager:
    """Manages all expenses: add, find, update, delete, totals and file saving."""

    def __init__(self):
        self.__expenses = []              
        self.__budget = DEFAULT_BUDGET    
        self.load_data()


    def load_data(self):
        """Read saved expenses from the JSON file."""
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
            self.__budget = float(data.get("budget", DEFAULT_BUDGET))
            self.__expenses = [create_expense_from_dict(item)
                               for item in data.get("expenses", [])]
            print(f"Loaded {len(self.__expenses)} saved expense(s).")
        except FileNotFoundError:
            print("No saved data found. Starting with an empty tracker.")
        except (json.JSONDecodeError, KeyError, ValueError, TypeError):
            print("Saved data file is damaged. Starting with an empty tracker.")

    def save_data(self):
        """Write all expenses to the JSON file."""
        try:
            os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
            data = {
                "budget": self.__budget,
                "expenses": [expense.to_dict() for expense in self.__expenses],
            }
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)
        except OSError as error:
            print("Could not save data:", error)

    def next_id(self):
        return max((e.expense_id for e in self.__expenses), default=0) + 1

    def add_expense(self, title, amount, category, expense_date, frequency=None):
        new_id = self.next_id()
        if frequency:
            expense = RecurringExpense(new_id, title, amount, category, expense_date, frequency)
        else:
            expense = Expense(new_id, title, amount, category, expense_date)
        self.__expenses.append(expense)
        self.save_data()
        return expense

    def get_all(self):
        """Return a copy of the list, sorted by date (newest first)."""
        return sorted(self.__expenses, key=lambda e: (e.expense_date, e.expense_id), reverse=True)

    def find_by_id(self, expense_id):
        for expense in self.__expenses:
            if expense.expense_id == expense_id:
                return expense
        return None

    def search(self, keyword):
        keyword = keyword.lower()
        results = []
        for expense in self.get_all():
            if (keyword in expense.title.lower() or keyword in expense.category.lower()
                    or keyword in expense.expense_date):
                results.append(expense)
        return results

    def update_expense(self, expense, title, amount, category, expense_date, frequency=None):
        expense.title = title
        expense.amount = amount
        expense.category = category
        expense.expense_date = expense_date
        if frequency is not None and isinstance(expense, RecurringExpense):
            expense.frequency = frequency
        self.save_data()

    def delete_expense(self, expense):
        self.__expenses.remove(expense)
        self.save_data()


    @property
    def budget(self):
        return self.__budget

    def set_budget(self, value):
        if value <= 0:
            raise ValueError("Budget must be greater than 0")
        self.__budget = float(value)
        self.save_data()

    
    def category_totals(self):
        totals = {}                                  
        for expense in self.__expenses:
            totals[expense.category] = totals.get(expense.category, 0) + expense.amount
        return totals

    def month_expenses(self, month):
        return [e for e in self.get_all() if e.get_month() == month]

    def months_available(self):
        months = {e.get_month() for e in self.__expenses}     
        return sorted(months)

def get_valid_int(prompt, low, high):
    """Ask for a whole number between low and high."""
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a whole number.")
            continue
        if low <= value <= high:
            return value
        print(f"Please enter a number between {low} and {high}.")


def get_valid_title(prompt, current=None):
    """Ask for a title: letters, numbers and a few symbols (2 to 40 characters)."""
    while True:
        text = input(prompt).strip()
        if text == "" and current is not None:
            return current
        if re.fullmatch(r"[A-Za-z0-9 .,&'-]{2,40}", text):
            return text[0].upper() + text[1:]
        print("Invalid title. Use 2 to 40 letters, numbers or spaces.")


def get_valid_text(prompt):
    """Ask for text that must not be empty."""
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("This field cannot be empty.")


def get_valid_amount(prompt, current=None):
    """Ask for an amount greater than 0."""
    while True:
        text = input(prompt).strip()
        if text == "" and current is not None:
            return current
        try:
            value = float(text)               
        except ValueError:
            print("Invalid input. Please enter a number like 250 or 99.50.")
            continue
        if not (0 < value <= 10000000):
            print("Amount must be greater than 0 and not more than 1,00,00,000.")
            continue
        return round(value, 2)


def get_valid_date(prompt, current=None):
    """Ask for a date in YYYY-MM-DD format. Pressing Enter gives today (or the old date)."""
    while True:
        text = input(prompt).strip()
        if text == "":
            return current if current is not None else date.today().isoformat()
        try:
            return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Invalid date. Use the format YYYY-MM-DD (example: 2026-12-11).")


def get_yes_no(prompt):
    """Ask a yes/no question. Returns True for yes and False for no."""
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type y or n.")


def choose_from_list(label, options, current=None):
    """Show a numbered list and return the option the user picks."""
    print(f"{label}:")
    for number, name in enumerate(options, start=1):
        print(f"  {number}. {name}")
    hint = f" (Enter to keep {current})" if current else ""
    while True:
        text = input(f"Choose {label.lower()} number{hint}: ").strip()
        if text == "" and current is not None:
            return current
        if text.isdigit() and 1 <= int(text) <= len(options):
            return options[int(text) - 1]
        print(f"Please enter a number between 1 and {len(options)}.")


def format_table(expenses):
    """Return a neat text table of expenses."""
    if not expenses:
        return "No expenses to show."
    lines = ["-" * 78,
             f"{'ID':<5}{'Date':<12}{'Title':<22}{'Category':<15}{'Amount (Rs.)':>12}  Type",
             "-" * 78]
    for e in expenses:
        lines.append(f"{e.expense_id:<5}{e.expense_date:<12}{e.title[:20]:<22}"
                     f"{e.category:<15}{e.amount:>12.2f}  {e.get_type_label()}")
    total = sum(e.amount for e in expenses)
    lines.append("-" * 78)
    lines.append(f"{'TOTAL':<54}{total:>12.2f}")
    return "\n".join(lines)


def format_category_summary(manager):
    """Return a text summary of spending per category with a small bar chart."""
    totals = manager.category_totals()
    if not totals:
        return "No expenses recorded yet."
    grand_total = sum(totals.values())
    lines = [f"{'Category':<16}{'Total (Rs.)':>12}{'Percent':>9}  Chart", "-" * 55]
    for category, amount in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        percent = amount / grand_total * 100
        bar = "#" * int(percent // 5)
        lines.append(f"{category:<16}{amount:>12.2f}{percent:>8.1f}%  {bar}")
    lines.append("-" * 55)
    lines.append(f"{'GRAND TOTAL':<16}{grand_total:>12.2f}")
    return "\n".join(lines)


def build_report_text(manager):
    """Build the full text report that is saved to a file."""
    now = datetime.now().strftime("%d-%m-%Y %H:%M")
    parts = [
        "=" * 78,
        "EXPENSE TRACKER - FULL REPORT",
        f"Generated on: {now}",
        "=" * 78,
        "",
        "ALL EXPENSES",
        format_table(manager.get_all()),
        "",
        "CATEGORY SUMMARY",
        format_category_summary(manager),
        "",
        f"Monthly budget: Rs. {manager.budget:.2f}",
    ]
    return "\n".join(parts)


def add_expense_ui(manager):
    print("\n--- Add New Expense ---")
    title = get_valid_title("Title (example: Lunch): ")
    amount = get_valid_amount("Amount in Rs.: ")
    category = choose_from_list("Category", CATEGORIES)
    expense_date = get_valid_date("Date YYYY-MM-DD (Enter for today): ")
    frequency = None
    if get_yes_no("Is this a recurring expense (rent, bill, subscription)?"):
        frequency = choose_from_list("Frequency", FREQUENCIES)

    expense = manager.add_expense(title, amount, category, expense_date, frequency)
    print("\nExpense added successfully!")
    print(expense.get_details())

    # Budget check for that month
    month_total = sum(e.amount for e in manager.month_expenses(expense.get_month()))
    if month_total > manager.budget:
        print(f"WARNING: {expense.get_month()} spending is Rs. {month_total:.2f}, "
              f"above your budget of Rs. {manager.budget:.2f}!")


def view_expenses_ui(manager):
    print("\n--- All Expenses ---")
    print(format_table(manager.get_all()))


def search_expenses_ui(manager):
    print("\n--- Search Expenses ---")
    keyword = get_valid_text("Enter a title, category or date to search: ")
    results = manager.search(keyword)
    if results:
        print(f"\nFound {len(results)} expense(s):")
        print(format_table(results))
    else:
        print("No matching expenses found.")


def update_expense_ui(manager):
    print("\n--- Update Expense ---")
    if not manager.get_all():
        print("There are no expenses to update.")
        return
    expense_id = get_valid_int("Enter the ID of the expense to update: ", 1, 999999)
    expense = manager.find_by_id(expense_id)
    if expense is None:
        print("No expense found with that ID.")
        return

    print("Current details:", expense.get_details())
    print("Press Enter to keep the current value.")
    title = get_valid_title(f"New title [{expense.title}]: ", expense.title)
    amount = get_valid_amount(f"New amount [{expense.amount:.2f}]: ", expense.amount)
    category = choose_from_list("Category", CATEGORIES, expense.category)
    expense_date = get_valid_date(f"New date [{expense.expense_date}]: ", expense.expense_date)
    frequency = None
    if isinstance(expense, RecurringExpense):
        frequency = choose_from_list("Frequency", FREQUENCIES, expense.frequency)

    manager.update_expense(expense, title, amount, category, expense_date, frequency)
    print("Expense updated successfully!")


def delete_expense_ui(manager):
    print("\n--- Delete Expense ---")
    if not manager.get_all():
        print("There are no expenses to delete.")
        return
    expense_id = get_valid_int("Enter the ID of the expense to delete: ", 1, 999999)
    expense = manager.find_by_id(expense_id)
    if expense is None:
        print("No expense found with that ID.")
        return
    print(expense.get_details())
    if get_yes_no("Are you sure you want to delete this expense?"):
        manager.delete_expense(expense)
        print("Expense deleted.")
    else:
        print("Delete cancelled.")


def category_summary_ui(manager):
    print("\n--- Category Summary ---")
    print(format_category_summary(manager))


def monthly_report_ui(manager):
    print("\n--- Monthly Report ---")
    available = manager.months_available()
    if available:
        print("Months with expenses:", ", ".join(available))
    default_month = date.today().strftime("%Y-%m")
    while True:
        month = input(f"Enter month as YYYY-MM (Enter for {default_month}): ").strip() or default_month
        if re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
            break
        print("Invalid month. Use the format YYYY-MM (example: 2026-12).")

    items = manager.month_expenses(month)
    if not items:
        print(f"No expenses found for {month}.")
        return

    total = sum(e.amount for e in items)
    budget = manager.budget
    print(f"\nExpenses for {month}:")
    print(format_table(items))
    print(f"\nTotal spent    : Rs. {total:.2f}")
    print(f"Monthly budget : Rs. {budget:.2f}")

    if total > budget:
        print(f"WARNING: Budget exceeded by Rs. {total - budget:.2f}!")
    elif total >= 0.8 * budget:
        print(f"CAUTION: You have used {total / budget * 100:.0f}% of your budget.")
    else:
        print(f"Good job! Rs. {budget - total:.2f} is still left in your budget.")

    top = max(items, key=lambda e: e.amount)
    print(f"Highest expense: {top.title} (Rs. {top.amount:.2f})")


def set_budget_ui(manager):
    print("\n--- Set Monthly Budget ---")
    print(f"Current budget: Rs. {manager.budget:.2f}")
    new_budget = get_valid_amount("Enter new monthly budget in Rs.: ")
    manager.set_budget(new_budget)
    print("Budget updated successfully!")


def export_report_ui(manager):
    print("\n--- Export Report ---")
    text = build_report_text(manager)
    try:
        os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
        with open(REPORT_FILE, "w", encoding="utf-8") as file:
            file.write(text)
        print("Report saved successfully at:")
        print(REPORT_FILE)
    except OSError as error:
        print("Could not save the report:", error)


def show_menu():
    print("\n" + "=" * 42)
    print("          EXPENSE TRACKER")
    print("=" * 42)
    print(" 1. Add expense")
    print(" 2. View all expenses")
    print(" 3. Search expenses")
    print(" 4. Update expense")
    print(" 5. Delete expense")
    print(" 6. Category summary")
    print(" 7. Monthly report and budget check")
    print(" 8. Set monthly budget")
    print(" 9. Export report to file")
    print(" 0. Exit")
    print("=" * 42)


def main():
    print("Welcome to the Expense Tracker!")
    manager = ExpenseManager()
    try:
        while True:
            show_menu()
            choice = get_valid_int("Enter your choice (0-9): ", 0, 9)
            if choice == 1:
                add_expense_ui(manager)
            elif choice == 2:
                view_expenses_ui(manager)
            elif choice == 3:
                search_expenses_ui(manager)
            elif choice == 4:
                update_expense_ui(manager)
            elif choice == 5:
                delete_expense_ui(manager)
            elif choice == 6:
                category_summary_ui(manager)
            elif choice == 7:
                monthly_report_ui(manager)
            elif choice == 8:
                set_budget_ui(manager)
            elif choice == 9:
                export_report_ui(manager)
            else:
                print("\nThank you for using the Expense Tracker. Goodbye!")
                break
    except (KeyboardInterrupt, EOFError):
        print("\n\nProgram stopped. Your data is already saved. Goodbye!")
if __name__ == "__main__":
    main()