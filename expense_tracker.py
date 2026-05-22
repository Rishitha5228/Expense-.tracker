import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime, date

FILE_NAME = "expenses.csv"

expenses = []
next_id = 1
current_edit_id = None


def load_expenses():
    global expenses, next_id

    expenses = []
    next_id = 1

    if not os.path.exists(FILE_NAME):
        return

    with open(FILE_NAME, "r", newline="") as file:
        reader = csv.reader(file)

        for row in reader:
            if len(row) < 4:
                continue

            dt_str, amount_str, desc, category = row[:4]

            try:
                amount = float(amount_str)
            except:
                continue

            expenses.append({
                "id": next_id,
                "date": dt_str,
                "amount": amount,
                "desc": desc,
                "category": category
            })

            next_id += 1


def save_expenses():
    with open(FILE_NAME, "w", newline="") as file:
        writer = csv.writer(file)

        for e in expenses:
            writer.writerow([
                e["date"],
                e["amount"],
                e["desc"],
                e["category"]
            ])


def parse_date_only(dt):
    try:
        return date.fromisoformat(dt.split()[0])
    except:
        return None


def get_filtered_expenses():
    search = search_var.get().strip().lower()
    category = filter_category_var.get()

    date_from = None
    date_to = None

    try:
        if date_from_var.get().strip():
            date_from = date.fromisoformat(date_from_var.get().strip())
    except:
        pass

    try:
        if date_to_var.get().strip():
            date_to = date.fromisoformat(date_to_var.get().strip())
    except:
        pass

    result = []

    for e in expenses:

        if category != "All" and e["category"] != category:
            continue

        if search:
            if search not in e["desc"].lower() and search not in e["category"].lower():
                continue

        expense_date = parse_date_only(e["date"])

        if date_from and expense_date and expense_date < date_from:
            continue

        if date_to and expense_date and expense_date > date_to:
            continue

        result.append(e)

    sort_option = sort_var.get()

    if sort_option == "Date (newest first)":
        result.sort(key=lambda x: x["date"], reverse=True)

    elif sort_option == "Date (oldest first)":
        result.sort(key=lambda x: x["date"])

    elif sort_option == "Amount (high to low)":
        result.sort(key=lambda x: x["amount"], reverse=True)

    elif sort_option == "Amount (low to high)":
        result.sort(key=lambda x: x["amount"])

    return result


def refresh_table():

    for row in table.get_children():
        table.delete(row)

    data = get_filtered_expenses()

    total = 0

    for e in data:

        total += e["amount"]

        table.insert(
            "",
            tk.END,
            iid=str(e["id"]),
            values=(
                e["date"],
                f"{e['amount']:.2f}",
                e["desc"],
                e["category"]
            )
        )

    total_label.config(text=f"Total: ₹{total:.2f}")
    status_label.config(
        text=f"Showing {len(data)} of {len(expenses)} expenses"
    )


def clear_form():
    global current_edit_id

    amount_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)

    category_var.set("Food")

    current_edit_id = None

    add_btn.config(text="Add Expense")
    status_label.config(text="Ready")


def add_or_update():

    if current_edit_id is None:
        add_expense()
    else:
        update_expense()


def add_expense():
    global next_id

    amount = amount_entry.get().strip()
    desc = desc_entry.get().strip()
    category = category_var.get()

    if not amount or not desc:
        messagebox.showerror("Error", "Please fill all fields.")
        return

    try:
        amount = float(amount)

    except:
        messagebox.showerror("Error", "Amount must be a number.")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    expenses.append({
        "id": next_id,
        "date": now,
        "amount": amount,
        "desc": desc,
        "category": category
    })

    next_id += 1

    save_expenses()
    refresh_table()
    clear_form()


def edit_selected():
    global current_edit_id

    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select an expense.")
        return

    item_id = int(selected[0])

    expense = next(
        (e for e in expenses if e["id"] == item_id),
        None
    )

    if not expense:
        return

    current_edit_id = item_id

    amount_entry.delete(0, tk.END)
    amount_entry.insert(0, str(expense["amount"]))

    desc_entry.delete(0, tk.END)
    desc_entry.insert(0, expense["desc"])

    category_var.set(expense["category"])

    add_btn.config(text="Update Expense")
    status_label.config(text=f"Editing #{item_id}")


def update_expense():
    global current_edit_id

    if current_edit_id is None:
        return

    amount = amount_entry.get().strip()
    desc = desc_entry.get().strip()
    category = category_var.get()

    if not amount or not desc:
        messagebox.showerror("Error", "Please fill all fields.")
        return

    try:
        amount = float(amount)

    except:
        messagebox.showerror("Error", "Amount must be a number.")
        return

    expense = next(
        (e for e in expenses if e["id"] == current_edit_id),
        None
    )

    if not expense:
        return

    expense["amount"] = amount
    expense["desc"] = desc
    expense["category"] = category

    save_expenses()
    refresh_table()
    clear_form()


def delete_selected():
    global expenses

    selected = table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Select an expense.")
        return

    item_id = int(selected[0])

    confirm = messagebox.askyesno(
        "Delete",
        "Delete selected expense?"
    )

    if not confirm:
        return

    expenses = [
        e for e in expenses
        if e["id"] != item_id
    ]

    save_expenses()
    refresh_table()
    clear_form()


light_theme = True


def apply_light_theme():

    root.configure(bg="#F4F4F4")

    for frame in (
            header_frame,
            form_frame,
            controls_frame,
            table_frame,
            bottom_frame
    ):
        frame.configure(bg="#F4F4F4")

    title_label.configure(bg="#F4F4F4", fg="#222222")
    total_label.configure(bg="#F4F4F4", fg="#222222")
    status_label.configure(bg="#F4F4F4", fg="#555555")

    for label in labels:
        label.configure(bg="#F4F4F4", fg="#222222")

    add_btn.configure(bg="#4CAF50", fg="white")
    edit_btn.configure(bg="#FF9800", fg="white")
    delete_btn.configure(bg="#F44336", fg="white")
    clear_btn.configure(bg="#607D8B", fg="white")
    theme_btn.configure(bg="#333333", fg="white")


def apply_dark_theme():

    root.configure(bg="#1E1E1E")

    for frame in (
            header_frame,
            form_frame,
            controls_frame,
            table_frame,
            bottom_frame
    ):
        frame.configure(bg="#1E1E1E")

    title_label.configure(bg="#1E1E1E", fg="white")
    total_label.configure(bg="#1E1E1E", fg="white")
    status_label.configure(bg="#1E1E1E", fg="#BBBBBB")

    for label in labels:
        label.configure(bg="#1E1E1E", fg="white")

    add_btn.configure(bg="#4CAF50", fg="white")
    edit_btn.configure(bg="#FF9800", fg="white")
    delete_btn.configure(bg="#F44336", fg="white")
    clear_btn.configure(bg="#607D8B", fg="white")
    theme_btn.configure(bg="white", fg="black")


def toggle_theme():
    global light_theme

    light_theme = not light_theme

    if light_theme:
        apply_light_theme()
        theme_btn.config(text="Dark Mode")
    else:
        apply_dark_theme()
        theme_btn.config(text="Light Mode")


root = tk.Tk()

root.title("Expense Tracker")
root.geometry("950x600")

style = ttk.Style()
style.theme_use("default")

style.configure(
    "Treeview",
    rowheight=28,
    font=("Arial", 10)
)

header_frame = tk.Frame(root)
header_frame.pack(fill="x", padx=20, pady=10)

form_frame = tk.Frame(root)
form_frame.pack(fill="x", padx=20, pady=5)

controls_frame = tk.Frame(root)
controls_frame.pack(fill="x", padx=20, pady=5)

table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

bottom_frame = tk.Frame(root)
bottom_frame.pack(fill="x", padx=20, pady=10)

title_label = tk.Label(
    header_frame,
    text="💸 Expense Tracker",
    font=("Arial", 22, "bold")
)

title_label.pack(side="left")

theme_btn = tk.Button(
    header_frame,
    text="Dark Mode",
    command=toggle_theme,
    width=12
)

theme_btn.pack(side="right")

amount_label = tk.Label(form_frame, text="Amount:")
amount_label.grid(row=0, column=0, sticky="w")

amount_entry = tk.Entry(form_frame, width=15)
amount_entry.grid(row=0, column=1, padx=5)

desc_label = tk.Label(form_frame, text="Description:")
desc_label.grid(row=0, column=2, sticky="w")

desc_entry = tk.Entry(form_frame, width=30)
desc_entry.grid(row=0, column=3, padx=5)

category_label = tk.Label(form_frame, text="Category:")
category_label.grid(row=1, column=0, sticky="w")

category_var = tk.StringVar(value="Food")

category_dropdown = ttk.Combobox(
    form_frame,
    textvariable=category_var,
    values=["Food", "Travel", "Shopping", "Bills", "Other"],
    state="readonly",
    width=13
)

category_dropdown.grid(row=1, column=1, padx=5)

add_btn = tk.Button(
    form_frame,
    text="Add Expense",
    command=add_or_update,
    width=15
)

add_btn.grid(row=1, column=2, padx=5)

edit_btn = tk.Button(
    form_frame,
    text="Edit Selected",
    command=edit_selected,
    width=15
)

edit_btn.grid(row=1, column=3, padx=5)

delete_btn = tk.Button(
    form_frame,
    text="Delete Selected",
    command=delete_selected,
    width=15
)

delete_btn.grid(row=1, column=4, padx=5)

clear_btn = tk.Button(
    form_frame,
    text="Clear Form",
    command=clear_form,
    width=12
)

clear_btn.grid(row=0, column=4, padx=5)

search_label = tk.Label(controls_frame, text="Search:")
search_label.grid(row=0, column=0, sticky="w")

search_var = tk.StringVar()

search_entry = tk.Entry(
    controls_frame,
    textvariable=search_var,
    width=20
)

search_entry.grid(row=0, column=1, padx=5)

filter_category_label = tk.Label(
    controls_frame,
    text="Category:"
)

filter_category_label.grid(row=0, column=2, sticky="w")

filter_category_var = tk.StringVar(value="All")

filter_category_dropdown = ttk.Combobox(
    controls_frame,
    textvariable=filter_category_var,
    values=["All", "Food", "Travel", "Shopping", "Bills", "Other"],
    state="readonly",
    width=13
)

filter_category_dropdown.grid(row=0, column=3, padx=5)

date_from_label = tk.Label(
    controls_frame,
    text="From:"
)

date_from_label.grid(row=1, column=0, sticky="w")

date_from_var = tk.StringVar()

date_from_entry = tk.Entry(
    controls_frame,
    textvariable=date_from_var,
    width=15
)

date_from_entry.grid(row=1, column=1, padx=5)

date_to_label = tk.Label(
    controls_frame,
    text="To:"
)

date_to_label.grid(row=1, column=2, sticky="w")

date_to_var = tk.StringVar()

date_to_entry = tk.Entry(
    controls_frame,
    textvariable=date_to_var,
    width=15
)

date_to_entry.grid(row=1, column=3, padx=5)

sort_label = tk.Label(
    controls_frame,
    text="Sort:"
)

sort_label.grid(row=0, column=4, sticky="w")

sort_var = tk.StringVar(
    value="Date (newest first)"
)

sort_dropdown = ttk.Combobox(
    controls_frame,
    textvariable=sort_var,
    values=[
        "Date (newest first)",
        "Date (oldest first)",
        "Amount (high to low)",
        "Amount (low to high)"
    ],
    state="readonly",
    width=22
)

sort_dropdown.grid(row=0, column=5, padx=5)

labels = [
    amount_label,
    desc_label,
    category_label,
    search_label,
    filter_category_label,
    date_from_label,
    date_to_label,
    sort_label
]


def update_filters(*args):
    refresh_table()


for variable in (
        search_var,
        filter_category_var,
        date_from_var,
        date_to_var,
        sort_var
):
    variable.trace_add("write", update_filters)

table = ttk.Treeview(
    table_frame,
    columns=("Date", "Amount", "Description", "Category"),
    show="headings"
)

table.heading("Date", text="Date & Time")
table.heading("Amount", text="Amount")
table.heading("Description", text="Description")
table.heading("Category", text="Category")

table.column("Date", width=180)
table.column("Amount", width=100, anchor="e")
table.column("Description", width=350)
table.column("Category", width=120)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)

table.configure(yscrollcommand=scrollbar.set)

table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

total_label = tk.Label(
    bottom_frame,
    text="Total: ₹0.00",
    font=("Arial", 12, "bold")
)

total_label.pack(side="left")

status_label = tk.Label(
    bottom_frame,
    text="Ready"
)

status_label.pack(side="right")

load_expenses()
apply_light_theme()
refresh_table()

root.mainloop()