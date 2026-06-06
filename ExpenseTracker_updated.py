import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
from datetime import datetime, date
import csv
import matplotlib.pyplot as plt

# =========================
# DATABASE SETUP
# =========================
def initialize_database():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root"
        )

        cursor = conn.cursor()

        cursor.execute("CREATE DATABASE IF NOT EXISTS ExpenseTracker")
        cursor.execute("USE ExpenseTracker")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INT AUTO_INCREMENT PRIMARY KEY,
                category VARCHAR(255),
                amount FLOAT,
                date DATE
            )
        """)

        conn.commit()
        return conn, cursor

    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"{err}")
        exit()


# =========================
# FUNCTIONS
# =========================
def add_expense(category, amount, expense_date):

    if not category or amount == "" or not expense_date:
        messagebox.showerror("Input Error", "All fields are required")
        return

    try:
        datetime.strptime(expense_date, "%Y-%m-%d")
    except ValueError:
        messagebox.showerror("Date Error", "Use YYYY-MM-DD format")
        return

    try:
        cursor.execute(
            "INSERT INTO expenses(category, amount, date) VALUES(%s,%s,%s)",
            (category, amount, expense_date)
        )

        conn.commit()

        messagebox.showinfo("Success", "Expense Added Successfully")

        clear_form()
        load_expenses()

    except mysql.connector.Error as err:
        messagebox.showerror("Error", f"{err}")


def load_expenses(filter_start=None, filter_end=None,
                  min_amount=None, max_amount=None):

    for row in tree.get_children():
        tree.delete(row)

    query = "SELECT * FROM expenses"
    params = []

    if filter_start and filter_end:
        query += " WHERE date BETWEEN %s AND %s"
        params = [filter_start, filter_end]

    elif min_amount is not None and max_amount is not None:
        query += " WHERE amount BETWEEN %s AND %s"
        params = [min_amount, max_amount]

    cursor.execute(query, params)
    expenses = cursor.fetchall()

    total = 0

    for expense in expenses:
        tree.insert("", tk.END, values=expense)
        total += expense[2]

    total_label_var.set(f"₹ {total:.2f}")


def clear_form():
    category_var.set("")
    amount_var.set("")
    date_var.set(date.today().strftime("%Y-%m-%d"))


def filter_by_amount():

    try:
        min_amt = float(min_amount_var.get())
        max_amt = float(max_amount_var.get())

        load_expenses(min_amount=min_amt, max_amount=max_amt)

    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers")


def export_to_csv():

    try:
        cursor.execute("SELECT * FROM expenses")
        rows = cursor.fetchall()

        if not rows:
            messagebox.showinfo("Info", "No data available")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv")]
        )

        if file_path:

            with open(file_path, "w", newline="") as file:

                writer = csv.writer(file)

                writer.writerow(["ID", "Category", "Amount", "Date"])

                writer.writerows(rows)

            messagebox.showinfo("Success", "Exported Successfully")

    except Exception as e:
        messagebox.showerror("Error", f"{e}")


def show_analysis():

    try:
        cursor.execute("""
            SELECT category, SUM(amount)
            FROM expenses
            GROUP BY category
        """)

        data = cursor.fetchall()

        if not data:
            messagebox.showinfo("Info", "No data available")
            return

        categories = [row[0] for row in data]
        amounts = [row[1] for row in data]

        plt.figure(figsize=(8, 5))
        plt.bar(categories, amounts, color="#ff9800")

        plt.title("Expense Analysis", fontsize=18)
        plt.xlabel("Category")
        plt.ylabel("Amount")

        plt.grid(axis="y", linestyle="--", alpha=0.4)

        plt.show()

    except Exception as e:
        messagebox.showerror("Error", f"{e}")


def delete_expense():

    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select an expense")
        return

    expense_id = tree.item(selected, "values")[0]

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this expense?"
    )

    if confirm:

        cursor.execute(
            "DELETE FROM expenses WHERE id=%s",
            (expense_id,)
        )

        conn.commit()

        load_expenses()

        messagebox.showinfo("Deleted", "Expense Deleted")


def reset_filters(event=None):
    min_amount_var.set("")
    max_amount_var.set("")
    load_expenses()


# =========================
# GUI
# =========================
def setup_gui():

    global root
    global tree
    global category_var, amount_var, date_var
    global min_amount_var, max_amount_var
    global total_label_var

    root = tk.Tk()

    root.title("Expense Tracker")
    root.geometry("1300x820")
    root.config(bg="#0f172a")

    # =========================
    # STYLE
    # =========================
    style = ttk.Style()

    style.theme_use("clam")

    style.configure(
        "Treeview",
        background="#1e293b",
        foreground="white",
        rowheight=35,
        fieldbackground="#1e293b",
        font=("Segoe UI", 11)
    )

    style.configure(
        "Treeview.Heading",
        background="#334155",
        foreground="white",
        font=("Segoe UI", 12, "bold")
    )

    style.map(
        "Treeview",
        background=[("selected", "#3b82f6")]
    )

    # =========================
    # TITLE
    # =========================
    title = tk.Label(
        root,
        text="💰 Expense Tracker Dashboard",
        bg="#0f172a",
        fg="white",
        font=("Segoe UI", 28, "bold")
    )

    title.pack(pady=20)

    # =========================
    # TOP FRAME
    # =========================
    top_frame = tk.Frame(
        root,
        bg="#1e293b",
        bd=0
    )

    top_frame.pack(
        padx=20,
        pady=10,
        fill=tk.X
    )

    category_var = tk.StringVar()
    amount_var = tk.StringVar()
    date_var = tk.StringVar(
        value=date.today().strftime("%Y-%m-%d")
    )

    labels = [
        ("Category", 0),
        ("Amount ₹", 2),
        ("Date", 4)
    ]

    for text, col in labels:

        tk.Label(
            top_frame,
            text=text,
            bg="#1e293b",
            fg="white",
            font=("Segoe UI", 11, "bold")
        ).grid(
            row=0,
            column=col,
            padx=10,
            pady=15
        )

    entry_style = {
        "font": ("Segoe UI", 11),
        "bg": "#334155",
        "fg": "white",
        "insertbackground": "white",
        "relief": "flat",
        "width": 18
    }

    tk.Entry(
        top_frame,
        textvariable=category_var,
        **entry_style
    ).grid(row=0, column=1)

    tk.Entry(
        top_frame,
        textvariable=amount_var,
        **entry_style
    ).grid(row=0, column=3)

    tk.Entry(
        top_frame,
        textvariable=date_var,
        **entry_style
    ).grid(row=0, column=5)

    # =========================
    # BUTTON STYLE
    # =========================
    button_style = {
        "font": ("Segoe UI", 10, "bold"),
        "bd": 0,
        "cursor": "hand2",
        "padx": 12,
        "pady": 8
    }

    tk.Button(
        top_frame,
        text="Add Expense",
        bg="#22c55e",
        fg="white",
        command=lambda: add_expense(
            category_var.get(),
            amount_var.get(),
            date_var.get()
        ),
        **button_style
    ).grid(row=0, column=6, padx=10)

    tk.Button(
        top_frame,
        text="Clear",
        bg="#ef4444",
        fg="white",
        command=clear_form,
        **button_style
    ).grid(row=0, column=7)

    # =========================
    # TABLE FRAME
    # =========================
    table_frame = tk.Frame(
        root,
        bg="#1e293b"
    )

    table_frame.pack(
        padx=20,
        pady=20,
        fill=tk.BOTH,
        expand=True
    )

    tree = ttk.Treeview(
        table_frame,
        columns=("ID", "Category", "Amount", "Date"),
        show="headings"
    )

    tree.heading("ID", text="ID")
    tree.heading("Category", text="Category")
    tree.heading("Amount", text="Amount ₹")
    tree.heading("Date", text="Date")

    tree.column("ID", width=80, anchor="center")
    tree.column("Category", width=300)
    tree.column("Amount", width=180, anchor="center")
    tree.column("Date", width=180, anchor="center")

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    tree.pack(fill=tk.BOTH, expand=True)

    # =========================
    # FILTER FRAME
    # =========================
    filter_frame = tk.Frame(
        root,
        bg="#1e293b"
    )

    filter_frame.pack(
        fill=tk.X,
        padx=20,
        pady=10
    )

    min_amount_var = tk.StringVar()
    max_amount_var = tk.StringVar()

    tk.Label(
        filter_frame,
        text="Min Amount",
        bg="#1e293b",
        fg="white",
        font=("Segoe UI", 10, "bold")
    ).grid(row=0, column=0, padx=10)

    tk.Entry(
        filter_frame,
        textvariable=min_amount_var,
        **entry_style
    ).grid(row=0, column=1)

    tk.Label(
        filter_frame,
        text="Max Amount",
        bg="#1e293b",
        fg="white",
        font=("Segoe UI", 10, "bold")
    ).grid(row=0, column=2, padx=10)

    tk.Entry(
        filter_frame,
        textvariable=max_amount_var,
        **entry_style
    ).grid(row=0, column=3)

    tk.Button(
        filter_frame,
        text="Filter",
        bg="#3b82f6",
        fg="white",
        command=filter_by_amount,
        **button_style
    ).grid(row=0, column=4, padx=10)

    tk.Button(
        filter_frame,
        text="Export CSV",
        bg="#8b5cf6",
        fg="white",
        command=export_to_csv,
        **button_style
    ).grid(row=0, column=5, padx=10)

    tk.Button(
        filter_frame,
        text="Analysis",
        bg="#f59e0b",
        fg="white",
        command=show_analysis,
        **button_style
    ).grid(row=0, column=6, padx=10)

    # =========================
    # BOTTOM FRAME
    # =========================
    bottom_frame = tk.Frame(
        root,
        bg="#0f172a"
    )

    bottom_frame.pack(fill=tk.X, pady=20)

    tk.Button(
        bottom_frame,
        text="Delete Selected Expense",
        bg="#dc2626",
        fg="white",
        command=delete_expense,
        **button_style
    ).pack(side=tk.LEFT, padx=20)

    total_label_var = tk.StringVar(
        value="₹ 0.00"
    )

    total_card = tk.Label(
        bottom_frame,
        textvariable=total_label_var,
        bg="#22c55e",
        fg="white",
        font=("Segoe UI", 20, "bold"),
        padx=25,
        pady=10
    )

    total_card.pack(side=tk.RIGHT, padx=20)

    # Keyboard shortcut
    root.bind("<F12>", reset_filters)

    load_expenses()

    root.mainloop()


# =========================
# MAIN
# =========================
conn, cursor = initialize_database()

setup_gui()

conn.close()