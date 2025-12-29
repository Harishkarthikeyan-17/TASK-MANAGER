import tkinter as tk
from tkinter import messagebox
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# if file is inside dashboards/, go one level up
if os.path.basename(BASE_DIR) == "dashboards":
    BASE_DIR = os.path.dirname(BASE_DIR)

DB_PATH = os.path.join(BASE_DIR, "task_management.db")

from dashboards.admin_dashboard import open_admin_dashboard
from dashboards.user_dashboard import open_user_dashboard


# ---------- DATABASE PATH SETUP ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "task_management.db")


# ---------- AUTHENTICATION ----------
def authenticate(username, password, role):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, password, employee_id, role
        FROM users
        WHERE username = ?
        AND password = ?
        AND role = ?
    """, (username, password, role))

    user = cursor.fetchone()
    conn.close()

    return user


# ---------- LOGIN HANDLER ----------
def enter_login():
    username = username_entry.get().strip()
    password = password_entry.get().strip()
    role = role_var.get()

    missing_fields = []

    if not username:
        missing_fields.append("Username")
    if not password:
        missing_fields.append("Password")
    if role == "":
        missing_fields.append("Login Type (Admin/User)")

    if missing_fields:
        messagebox.showerror(
            "Missing Fields",
            "Please enter the following:\n\n" + "\n".join(missing_fields)
        )
        return

    user = authenticate(username, password, role.lower())

    if user:
        employee_id = user[2]  # employee_id
        window.destroy()

        if role.lower() == "admin":
            open_admin_dashboard()
        else:
            open_user_dashboard(employee_id)

    else:
        messagebox.showerror("Status", "User is OUT ❌")


# ---------- MAIN WINDOW ----------
window = tk.Tk()
window.title("Task Management System - Login")
window.geometry("420x420")
window.resizable(False, False)

# Title
tk.Label(
    window,
    text="Welcome",
    font=("Arial", 20, "bold")
).pack(pady=10)

tk.Label(
    window,
    text="Task Management System",
    font=("Arial", 12),
    fg="gray"
).pack(pady=5)

# Username
tk.Label(window, text="Username").pack(pady=(20, 5))
username_entry = tk.Entry(window, width=30)
username_entry.pack()

# Password
tk.Label(window, text="Password").pack(pady=(15, 5))
password_entry = tk.Entry(window, width=30, show="*")
password_entry.pack()

# Role Selection
tk.Label(window, text="Login As").pack(pady=(20, 5))

role_var = tk.StringVar(value="")

role_frame = tk.Frame(window)
role_frame.pack()

tk.Radiobutton(
    role_frame, text="Admin", variable=role_var, value="Admin"
).grid(row=0, column=0, padx=20)

tk.Radiobutton(
    role_frame, text="User", variable=role_var, value="User"
).grid(row=0, column=1, padx=20)

# Enter Button
tk.Button(
    window,
    text="ENTER",
    width=25,
    height=2,
    bg="#4facfe",
    fg="white",
    font=("Arial", 10, "bold"),
    command=enter_login
).pack(pady=30)

# Start App
window.mainloop()
