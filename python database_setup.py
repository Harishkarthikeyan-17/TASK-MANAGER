# import sqlite3
# import os

# conn = sqlite3.connect("task_management.db")
# cursor = conn.cursor()

# # Add priority column (if not exists)
# try:
#     cursor.execute("ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'Medium'")
# except sqlite3.OperationalError:
#     pass

# # Add review column (if not exists)
# try:
#     cursor.execute("ALTER TABLE tasks ADD COLUMN review TEXT DEFAULT ''")
# except sqlite3.OperationalError:
#     pass

# conn.commit()
# conn.close()

# print("Database updated successfully")

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# # if file is inside dashboards/, go one level up
# if os.path.basename(BASE_DIR) == "dashboards":
#     BASE_DIR = os.path.dirname(BASE_DIR)

# DB_PATH = os.path.join(BASE_DIR, "task_management.db")

# DB_PATH = os.path.join(os.path.dirname(__file__), "task_management.db")

# conn = sqlite3.connect(DB_PATH)
# cursor = conn.cursor()

# # USERS TABLE
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS users
#  (
#     username TEXT PRIMARY KEY,
#     password TEXT NOT NULL,
#     employee_id TEXT UNIQUE NOT NULL,
#     role TEXT NOT NULL
# )
# """)

# # TASKS TABLE
# cursor.execute("""
# CREATE TABLE IF NOT EXISTS users
# (
#     task_id INTEGER PRIMARY KEY AUTOINCREMENT,
#     task_name TEXT NOT NULL,
#     task_description TEXT,
#     deadline TEXT,
#     status TEXT ,
#     priority TEXT,
#     review TEXT,           
#     employee_id TEXT NOT NULL
# )
# """)

# # INSERT DEFAULT USERS
# cursor.execute(
#     "INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?)",
#     ("admin", "admin123", "EMP001", "admin")
# )


# cursor.execute(
#     "INSERT OR IGNORE INTO users VALUES (?, ?, ?, ?)",
#     ("user1", "user123", "EMP002", "user")
# )


# conn.commit()
# conn.close()

# print("✅ Database created with users and tasks tables")
import sqlite3
import os

# Always create DB in project root
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "task_management.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------------- USERS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    employee_id TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL
)
""")

# ---------------- TASKS TABLE ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    task_description TEXT,
    deadline TEXT,
    employee_id TEXT NOT NULL,
    status TEXT DEFAULT 'Ongoing',
    priority TEXT DEFAULT 'Medium',
    review TEXT DEFAULT ''
)
""")

# ---------------- INSERT DUMMY USERS ----------------
users = [
    ("admin", "admin123", "EMP001", "admin"),
    ("user1", "user123", "EMP002", "user"),
    ("user2", "user123", "EMP003", "user")
]

for user in users:
    try:
        cursor.execute(
            "INSERT INTO users (username, password, employee_id, role) VALUES (?, ?, ?, ?)",
            user
        )
    except sqlite3.IntegrityError:
        pass

# ---------------- INSERT DUMMY TASKS ----------------
tasks = [
    ("Prepare Report", "Prepare Q1 financial report", "2026-01-10", "EMP002", "Ongoing", "High", ""),
    ("Testing Module", "Test login & dashboard modules", "2026-01-15", "EMP003", "Ongoing", "Medium", "")
]

for task in tasks:
    try:
        cursor.execute("""
            INSERT INTO tasks
            (task_name, task_description, deadline, employee_id, status, priority, review)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, task)
    except sqlite3.IntegrityError:
        pass

conn.commit()
conn.close()

print("✅ Database created successfully with users & tasks")
print("📁 Location:", DB_PATH)
