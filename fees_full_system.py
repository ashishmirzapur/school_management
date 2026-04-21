# FULL FEES MANAGEMENT SYSTEM (Monthly / Quarterly / Half-Yearly / Yearly + Discount + Fine)
# ---------------------------------------------------------------
# Ready-to-Run Backend Engine + Student Search + Fee Assignment
# CustomTkinter UI Compatible

import sqlite3
from datetime import datetime
from dateutil.relativedelta import relativedelta

DB = "students.db"

# ------------------------------
# 1. DATABASE INITIAL SETUP
# ------------------------------
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        admission_no TEXT UNIQUE,
        name TEXT,
        class TEXT,
        section TEXT,
        phone TEXT
    )
    """)

    # STRUCTURES TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS fee_structures (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        base_amount REAL,
        frequency TEXT,
        discount_percent REAL DEFAULT 0,
        fine_per_day REAL DEFAULT 0
    )
    """)

    # ASSIGNMENT TABLE
    c.execute("""
    CREATE TABLE IF NOT EXISTS fee_assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        structure_id INTEGER,
        assigned_on TEXT,
        due_date TEXT,
        next_due_date TEXT,
        base_amount REAL,
        discount_amount REAL,
        fine_amount REAL,
        total_payable REAL,
        status TEXT DEFAULT 'UNPAID',
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(structure_id) REFERENCES fee_structures(id)
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ------------------------------
# 2. FEE CALCULATION ENGINE
# ------------------------------

def calculate_next_due(due_date, frequency):
    dt = datetime.strptime(due_date, "%Y-%m-%d")

    if frequency == "MONTHLY":
        return (dt + relativedelta(months=1)).strftime("%Y-%m-%d")
    elif frequency == "QUARTERLY":
        return (dt + relativedelta(months=3)).strftime("%Y-%m-%d")
    elif frequency == "HALFYEARLY":
        return (dt + relativedelta(months=6)).strftime("%Y-%m-%d")
    elif frequency == "YEARLY":
        return (dt + relativedelate(years=1)).strftime("%Y-%m-%d")
    else:
        return due_date


def calculate_bill(base_amount, discount_percent, fine_per_day, due_date):
    # DISCOUNT
    discount_amount = base_amount * (discount_percent / 100)

    # FINE calculation
    due = datetime.strptime(due_date, "%Y-%m-%d")
    today = datetime.now()

    if today.date() > due.date():
        days_late = (today.date() - due.date()).days
        fine_amount = fine_per_day * days_late
    else:
        fine_amount = 0

    total = base_amount - discount_amount + fine_amount

    return discount_amount, fine_amount, total


# ------------------------------
# 3. ASSIGN FEE TO STUDENT
# ------------------------------

def assign_fee(student_id, structure_id, due_date):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # FETCH STRUCTURE INFO
    c.execute("SELECT base_amount, frequency, discount_percent, fine_per_day FROM fee_structures WHERE id=?", (structure_id,))
    row = c.fetchone()

    if not row:
        conn.close()
        raise Exception("Invalid structure")

    base, freq, disc, fine = row

    # CALCULATE billing
    discount_amt, fine_amt, total = calculate_bill(base, disc, fine, due_date)

    # NEXT DUE DATE
    next_due = calculate_next_due(due_date, freq)

    # INSERT
    c.execute("""
        INSERT INTO fee_assignments
        (student_id, structure_id, assigned_on, due_date, next_due_date,
         base_amount, discount_amount, fine_amount, total_payable, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        student_id, structure_id, datetime.now().strftime("%Y-%m-%d"),
        due_date, next_due, base, discount_amt, fine_amt, total, "UNPAID"
    ))

    conn.commit()
    conn.close()

    return {
        "base": base,
        "discount": discount_amt,
        "fine": fine_amt,
        "total": total,
        "next_due": next_due
    }


# ------------------------------
# 4. GET STUDENT LAST BILL
# ------------------------------

def get_last_bill(student_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        SELECT fs.name, fa.base_amount, fa.discount_amount,
               fa.fine_amount, fa.total_payable, fa.due_date, fa.next_due_date
        FROM fee_assignments fa
        JOIN fee_structures fs ON fs.id = fa.structure_id
        WHERE fa.student_id=?
        ORDER BY fa.id DESC LIMIT 1
    """, (student_id,))
    row = c.fetchone()
    conn.close()
    return row


# ------------------------------
# 5. AUTO CREATE DEMO DATA
# ------------------------------

def load_demo_data():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # Students
    c.execute("SELECT COUNT(*) FROM students")
    if c.fetchone()[0] == 0:
        students = [
            ("ADM01", "Rajesh", "5", "A", "9000000001"),
            ("ADM02", "Meena", "6", "B", "9000000002"),
            ("ADM03", "Amit", "7", "A", "9000000003")
        ]
        c.executemany("INSERT INTO students (admission_no, name, class, section, phone) VALUES (?, ?, ?, ?, ?)", students)

    # Fee Structures
    c.execute("SELECT COUNT(*) FROM fee_structures")
    if c.fetchone()[0] == 0:
        structures = [
            ("Monthly", 500, "MONTHLY", 0, 10),
            ("Quarterly", 1500, "QUARTERLY", 5, 20),
            ("Half-Yearly", 2500, "HALFYEARLY", 10, 15),
            ("Yearly", 5000, "YEARLY", 15, 50)
        ]
        c.executemany("INSERT INTO fee_structures (name, base_amount, frequency, discount_percent, fine_per_day) VALUES (?, ?, ?, ?, ?)", structures)

    conn.commit()
    conn.close()

load_demo_data()
