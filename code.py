"""
Student Expense Tracker
========================
A command-line application to help students track daily expenses,
set monthly budgets, and generate spending summaries.

Author: BYOP Project
Course: Python Programming
"""

import json
import os
import csv
from datetime import datetime, date
from collections import defaultdict


# ─── File path for persistent storage ───────────────────────────────────────
DATA_FILE = "expenses.json"

# ─── Expense Categories ──────────────────────────────────────────────────────
CATEGORIES = [
    "Food & Canteen",
    "Transport",
    "Books & Stationery",
    "Hostel / Rent",
    "Entertainment",
    "Health & Medicine",
    "Clothing",
    "Other",
]


# ─── Data Load / Save ────────────────────────────────────────────────────────
def load_data():
    """Load expense data from the JSON file."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"expenses": [], "budget": {}}


def save_data(data):
    """Persist expense data to the JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ─── Core Functions ──────────────────────────────────────────────────────────
def add_expense(data):
    """Prompt user to add a new expense entry."""
    print("\n--- Add New Expense ---")

    # Amount
    while True:
        try:
            amount = float(input("Amount (₹): ").strip())
            if amount <= 0:
                print("  Amount must be positive.")
                continue
            break
        except ValueError:
            print("  Please enter a valid number.")

    # Category
    print("Categories:")
    for i, cat in enumerate(CATEGORIES, 1):
        print(f"  {i}. {cat}")
    while True:
        try:
            choice = int(input("Choose category (1-8): ").strip())
            if 1 <= choice <= len(CATEGORIES):
                category = CATEGORIES[choice - 1]
                break
            print("  Invalid choice.")
        except ValueError:
            print("  Enter a number.")

    description = input("Description (optional): ").strip() or "—"

    # Date — default today
    date_str = input("Date (YYYY-MM-DD) [leave blank for today]: ").strip()
    if not date_str:
        date_str = str(date.today())
    else:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print("  Invalid date format. Using today.")
            date_str = str(date.today())

    expense = {
        "id": len(data["expenses"]) + 1,
        "amount": amount,
        "category": category,
        "description": description,
        "date": date_str,
    }
    data["expenses"].append(expense)
    save_data(data)
    print(f"\n  ✓ Expense of ₹{amount:.2f} added under '{category}'.")

    # Budget warning
    month = date_str[:7]
    budget = data["budget"].get(month)
    if budget:
        monthly_total = sum(
            e["amount"] for e in data["expenses"] if e["date"].startswith(month)
        )
        if monthly_total > budget:
            print(
                f"\n  ⚠️  Warning: You've exceeded your monthly budget of ₹{budget:.2f}!"
                f" (Spent: ₹{monthly_total:.2f})"
            )
        elif monthly_total > 0.85 * budget:
            print(
                f"\n  ⚠️  Heads up: You've used {(monthly_total/budget)*100:.1f}% of your"
                f" monthly budget (₹{monthly_total:.2f} / ₹{budget:.2f})."
            )


def view_expenses(data):
    """Display all expenses, optionally filtered by month."""
    print("\n--- View Expenses ---")
    expenses = data["expenses"]

    if not expenses:
        print("  No expenses recorded yet.")
        return

    filter_month = input("Filter by month (YYYY-MM) or press Enter to see all: ").strip()
    if filter_month:
        expenses = [e for e in expenses if e["date"].startswith(filter_month)]
        if not expenses:
            print(f"  No expenses found for {filter_month}.")
            return

    print(f"\n{'ID':<5} {'Date':<12} {'Category':<22} {'Amount':>10}  Description")
    print("-" * 68)
    total = 0
    for e in expenses:
        print(
            f"{e['id']:<5} {e['date']:<12} {e['category']:<22} ₹{e['amount']:>8.2f}  {e['description']}"
        )
        total += e["amount"]
    print("-" * 68)
    print(f"{'TOTAL':<40} ₹{total:>8.2f}")


def monthly_summary(data):
    """Show a category-wise breakdown for a given month."""
    print("\n--- Monthly Summary ---")
    expenses = data["expenses"]
    if not expenses:
        print("  No expenses recorded yet.")
        return

    month = input("Enter month (YYYY-MM) [leave blank for current month]: ").strip()
    if not month:
        month = str(date.today())[:7]

    filtered = [e for e in expenses if e["date"].startswith(month)]
    if not filtered:
        print(f"  No expenses for {month}.")
        return

    category_totals = defaultdict(float)
    for e in filtered:
        category_totals[e["category"]] += e["amount"]

    grand_total = sum(category_totals.values())
    budget = data["budget"].get(month)

    print(f"\n  Summary for {month}")
    print(f"  {'Category':<25} {'Amount':>10}  {'% of Spend':>12}")
    print("  " + "-" * 50)
    for cat, amt in sorted(category_totals.items(), key=lambda x: -x[1]):
        pct = (amt / grand_total * 100) if grand_total else 0
        bar = "█" * int(pct / 5)
        print(f"  {cat:<25} ₹{amt:>8.2f}  {pct:>6.1f}%  {bar}")
    print("  " + "-" * 50)
    print(f"  {'TOTAL':<25} ₹{grand_total:>8.2f}")

    if budget:
        remaining = budget - grand_total
        status = "✓ Under budget" if remaining >= 0 else "✗ Over budget"
        print(f"\n  Monthly Budget : ₹{budget:.2f}")
        print(f"  Remaining      : ₹{abs(remaining):.2f} ({status})")
    else:
        print(f"\n  No budget set for {month}. Use option 4 to set one.")


def set_budget(data):
    """Set or update the monthly spending budget."""
    print("\n--- Set Monthly Budget ---")
    month = input("Enter month (YYYY-MM) [leave blank for current month]: ").strip()
    if not month:
        month = str(date.today())[:7]

    while True:
        try:
            amount = float(input(f"Budget for {month} (₹): ").strip())
            if amount <= 0:
                print("  Amount must be positive.")
                continue
            break
        except ValueError:
            print("  Please enter a valid number.")

    data["budget"][month] = amount
    save_data(data)
    print(f"\n  ✓ Budget of ₹{amount:.2f} set for {month}.")


def delete_expense(data):
    """Remove an expense entry by its ID."""
    print("\n--- Delete Expense ---")
    try:
        eid = int(input("Enter Expense ID to delete: ").strip())
    except ValueError:
        print("  Invalid ID.")
        return

    for i, e in enumerate(data["expenses"]):
        if e["id"] == eid:
            confirm = input(
                f"  Delete ₹{e['amount']:.2f} on {e['date']} ({e['category']})? (y/n): "
            ).strip().lower()
            if confirm == "y":
                data["expenses"].pop(i)
                save_data(data)
                print("  ✓ Expense deleted.")
            else:
                print("  Cancelled.")
            return
    print(f"  No expense found with ID {eid}.")


def export_csv(data):
    """Export all expenses to a CSV file."""
    print("\n--- Export to CSV ---")
    filename = input("Enter filename [default: expenses_export.csv]: ").strip()
    if not filename:
        filename = "expenses_export.csv"
    if not filename.endswith(".csv"):
        filename += ".csv"

    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "date", "category", "amount", "description"])
        writer.writeheader()
        writer.writerows(data["expenses"])

    print(f"  ✓ Exported {len(data['expenses'])} records to '{filename}'.")


# ─── Main Menu ───────────────────────────────────────────────────────────────
def print_menu():
    print("\n" + "=" * 45)
    print("     🎓  Student Expense Tracker  🎓")
    print("=" * 45)
    print("  1. Add Expense")
    print("  2. View All Expenses")
    print("  3. Monthly Summary")
    print("  4. Set Monthly Budget")
    print("  5. Delete an Expense")
    print("  6. Export to CSV")
    print("  0. Exit")
    print("=" * 45)


def main():
    data = load_data()
    print("\nWelcome to Student Expense Tracker!")
    while True:
        print_menu()
        choice = input("  Choose an option: ").strip()
        if choice == "1":
            add_expense(data)
        elif choice == "2":
            view_expenses(data)
        elif choice == "3":
            monthly_summary(data)
        elif choice == "4":
            set_budget(data)
        elif choice == "5":
            delete_expense(data)
        elif choice == "6":
            export_csv(data)
        elif choice == "0":
            print("\n  Goodbye! Keep tracking your expenses. 💰\n")
            break
        else:
            print("  Invalid option. Please try again.")


if __name__ == "__main__":
    main()