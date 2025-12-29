import tkinter as tk
from tkinter import messagebox, scrolledtext
import sqlite3
import os
from datetime import datetime

# ===================== PATH =====================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "task_management.db")

# ===================== DB =====================
def get_connection():
    return sqlite3.connect(DB_PATH)

# ===================== COLOR HELPERS =====================
def priority_color(priority):
    return {"High": "red", "Medium": "orange", "Low": "green"}.get(priority, "black")

def deadline_color(deadline):
    try:
        due = datetime.strptime(deadline, "%Y-%m-%d").date()
        today = datetime.today().date()
        days = (due - today).days
        if days < 0:
            return "red"
        elif days <= 3:
            return "orange"
        return "green"
    except:
        return "black"

def is_future_date(date_text):
    try:
        d = datetime.strptime(date_text, "%Y-%m-%d").date()
        return d >= datetime.today().date()
    except:
        return False

# ===================== ADD USER =====================
def add_user_popup():
    popup = tk.Toplevel()
    popup.title("Add User")
    popup.geometry("300x300")

    tk.Label(popup, text="Username").pack()
    username = tk.Entry(popup)
    username.pack()

    tk.Label(popup, text="Password").pack()
    password = tk.Entry(popup, show="*")
    password.pack()

    tk.Label(popup, text="Employee ID").pack()
    emp_id = tk.Entry(popup)
    emp_id.pack()

    def save_user():
        if not all([username.get(), password.get(), emp_id.get()]):
            messagebox.showerror("Error", "All fields required")
            return

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password, employee_id, role) VALUES (?, ?, ?, 'user')",
                (username.get(), password.get(), emp_id.get())
            )
            conn.commit()
            messagebox.showinfo("Success", "User added successfully")
            popup.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Employee ID already exists")
        conn.close()

    tk.Button(popup, text="Add User", command=save_user).pack(pady=10)

# ===================== ASSIGN TASK =====================
def assign_task_popup(refresh):
    popup = tk.Toplevel()
    popup.title("Assign Task")
    popup.geometry("400x450")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT employee_id FROM users WHERE role='user'")
    users = [u[0] for u in cursor.fetchall()]
    conn.close()

    if not users:
        messagebox.showerror("Error", "No users found")
        popup.destroy()
        return

    tk.Label(popup, text="Task Name").pack()
    task_name = tk.Entry(popup)
    task_name.pack()

    tk.Label(popup, text="Description").pack()
    desc = scrolledtext.ScrolledText(popup, height=5)
    desc.pack()

    tk.Label(popup, text="Deadline (YYYY-MM-DD)").pack()
    deadline = tk.Entry(popup)
    deadline.pack()

    tk.Label(popup, text="Priority").pack()
    priority = tk.StringVar(value="Medium")
    tk.OptionMenu(popup, priority, "High", "Medium", "Low").pack()

    tk.Label(popup, text="Assign To").pack()
    emp = tk.StringVar(value=users[0])
    tk.OptionMenu(popup, emp, *users).pack()

    def save_task():
        if not all([task_name.get(), desc.get("1.0", "end").strip(), deadline.get()]):
            messagebox.showerror("Error", "All fields required")
            return

        if not is_future_date(deadline.get()):
            messagebox.showerror("Invalid Date", "Deadline must be today or future date")
            return

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tasks (task_name, task_description, deadline, employee_id, status, priority)
            VALUES (?, ?, ?, ?, 'Ongoing', ?)
        """, (
            task_name.get(),
            desc.get("1.0", "end").strip(),
            deadline.get(),
            emp.get(),
            priority.get()
        ))
        conn.commit()
        conn.close()

        popup.destroy()
        refresh()

    tk.Button(popup, text="Assign Task", command=save_task).pack(pady=10)

# ===================== STATUS =====================
def update_status(task_id, status):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET status=? WHERE task_id=?", (status, task_id))
    conn.commit()
    conn.close()

# ===================== REVIEW =====================
def add_review(task_id, refresh):
    popup = tk.Toplevel()
    popup.title("Add Review")

    review = tk.StringVar(value="Good")
    tk.OptionMenu(popup, review, "Bad", "Good", "Best").pack(pady=10)

    def save():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET review=? WHERE task_id=?", (review.get(), task_id))
        conn.commit()
        conn.close()
        popup.destroy()
        refresh()

    tk.Button(popup, text="Save Review", command=save).pack()

# ===================== DELETE =====================
def delete_task(task_id, refresh):
    if not messagebox.askyesno("Confirm", "Delete this task?"):
        return
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE task_id=?", (task_id,))
    conn.commit()
    conn.close()
    refresh()

# ===================== ADMIN DASHBOARD =====================
def open_admin_dashboard():
    window = tk.Tk()
    window.title("Admin Dashboard")
    window.geometry("1000x600")

    tk.Label(window, text="Admin Dashboard", font=("Arial", 16, "bold")).pack(pady=10)

    top = tk.Frame(window)
    top.pack()

    tk.Button(top, text="+ Add User", command=add_user_popup).pack(side="left", padx=5)
    tk.Button(top, text="+ Assign Task", command=lambda: assign_task_popup(load_tasks)).pack(side="left", padx=5)

    canvas = tk.Canvas(window)
    scrollbar = tk.Scrollbar(window, command=canvas.yview)
    frame = tk.Frame(canvas)

    canvas.create_window((0, 0), window=frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def load_tasks():
        for w in frame.winfo_children():
            w.destroy()

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT task_id, task_name, employee_id, deadline, status, priority, review
            FROM tasks
            ORDER BY employee_id
        """)
        tasks = cursor.fetchall()
        conn.close()

        for t in tasks:
            task_id, name, emp, deadline, status, priority, review = t

            card = tk.Frame(frame, relief="ridge", borderwidth=2, padx=10, pady=5)
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(
                card,
                text=f"{name} | {emp} | Priority: {priority}",
                fg=priority_color(priority),
                font=("Arial", 10, "bold")
            ).pack(anchor="w")

            tk.Label(
                card,
                text=f"Deadline: {deadline}",
                fg=deadline_color(deadline),
                font=("Arial", 9, "bold")
            ).pack(anchor="w")

            status_var = tk.StringVar(value=status)
            tk.OptionMenu(
                card, status_var,
                "Ongoing", "Completed", "Dropped",
                command=lambda s, i=task_id: update_status(i, s)
            ).pack(side="left")

            tk.Button(card, text="Review",
                      command=lambda i=task_id: add_review(i, load_tasks)).pack(side="left", padx=5)

            tk.Button(card, text="Delete",
                      command=lambda i=task_id: delete_task(i, load_tasks)).pack(side="left", padx=5)

    load_tasks()
    window.mainloop()
