import tkinter as tk
from tkinter import messagebox, scrolledtext
import sqlite3
import os
from datetime import datetime

def deadline_color(deadline):
    try:
        due = datetime.strptime(deadline, "%Y-%m-%d").date()
        today = datetime.today().date()
        days_left = (due - today).days

        if days_left < 0:
            return "red"
        elif days_left <= 3:
            return "orange"
        else:
            return "green"
    except:
        return "black"


def priority_color(priority):
    if priority == "High":
        return "red"
    elif priority == "Medium":
        return "orange"
    elif priority == "Low":
        return "green"
    return "black"

# Database path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "task_management.db")

# Update task status function
def update_task_status(task_id, new_status):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET status=? WHERE task_id=?", (new_status, task_id))
    conn.commit()
    conn.close()

# User dashboard
def open_user_dashboard(employee_id):
    window = tk.Tk()
    window.title("User Dashboard")
    window.geometry("900x600")

    tk.Label(window, text=f"Welcome to User Dashboard | Employee ID: {employee_id}", font=("Arial", 16, "bold")).pack(pady=10)

    # Scrollable frame
    canvas = tk.Canvas(window)
    scrollbar = tk.Scrollbar(window, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas)

    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Fetch tasks
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT task_id, task_name, task_description, deadline, status, priority, review
        FROM tasks
        WHERE employee_id=?
        ORDER BY task_id
    """, (employee_id,))
    tasks = cursor.fetchall()
    conn.close()

    if not tasks:
        tk.Label(scrollable_frame, text="No tasks assigned.", fg="gray").pack(pady=20)
        window.mainloop()
        return

    # Display tasks
    for task in tasks:
        task_id, name, desc, deadline, status, priority, review = task

        card = tk.Frame(scrollable_frame, relief="ridge", borderwidth=2, padx=12, pady=10)
        card.pack(fill="x", padx=15, pady=8)

        tk.Label(card, text=f"Task Name: {name}", font=("Arial", 11, "bold")).pack(anchor="w")
        tk.Label(card, text=f"Description: {desc}").pack(anchor="w", pady=2)
        tk.Label(
            card,
            text=f"Deadline: {deadline}",
            fg=deadline_color(deadline),
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=2)

        #color coding change
        tk.Label(
        card,
        text=f"Priority: {priority}",
        fg=priority_color(priority),
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=2)
#________
        tk.Label(card, text=f"Admin Review: {review}").pack(anchor="w", pady=2)

        tk.Label(card, text="Status:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(6, 2))
        status_var = tk.StringVar(value=status)
        tk.OptionMenu(card, status_var, "Ongoing", "Completed", "Dropped",
                      command=lambda new_status, t_id=task_id: update_task_status(t_id, new_status)).pack(anchor="w")

    window.mainloop()
