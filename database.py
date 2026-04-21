# database.py → FINAL SHARED DB
# Academic + Exam + Accounts + Salary (Stable)

import sqlite3
import os
import shutil

DB_FILE = "students.db"
os.makedirs("photos", exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# =====================================================
# STUDENT COLUMN MIGRATION
# =====================================================
def ensure_student_columns(c):

    cols = [row[1] for row in c.execute("PRAGMA table_info(students)")]

    for col in ("sr_no", "roll_no", "pen_no", "apaar_id"):
        if col not in cols:
            c.execute(f"ALTER TABLE students ADD COLUMN {col} TEXT")

    if "pen" in cols and "pen_no" in cols:
        c.execute("""
        UPDATE students
        SET pen_no = pen
        WHERE pen_no IS NULL
        """)


# =====================================================
# DATABASE INIT
# =====================================================
def init_db():

    conn = get_connection()
    c = conn.cursor()

    # ---------------- USERS ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        mobile TEXT,
        must_change INTEGER DEFAULT 1,
        must_register_mobile INTEGER DEFAULT 1,
        otp_code TEXT,
        otp_expires_at TEXT
    )
    """)

    # ---------------- STUDENTS ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        admission_no TEXT UNIQUE,
        sr_no TEXT,
        roll_no TEXT,
        name TEXT NOT NULL,
        father_name TEXT,
        mother_name TEXT,
        gender TEXT,
        religion TEXT,
        category TEXT,
        phone TEXT,
        aadhaar_no TEXT UNIQUE,
        pen TEXT,
        pen_no TEXT,
        apaar_id TEXT,
        address TEXT,
        class TEXT,
        section TEXT,
        dob TEXT,
        admission_date TEXT,
        photo_path TEXT,
        blood_group TEXT,
        nationality TEXT DEFAULT 'Indian',
        previous_school TEXT,
        status TEXT DEFAULT 'Active'
    )
    """)

    ensure_student_columns(c)

    # ---------------- EMPLOYEES ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id TEXT UNIQUE,
        full_name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        job_title TEXT,
        joining_date TEXT,
        salary REAL,
        department TEXT,
        photo_path TEXT,
        status TEXT DEFAULT 'Active',
        created_at TEXT DEFAULT (datetime('now','localtime'))
    )
    """)

    # =====================================================
    # SALARY STRUCTURE
    # =====================================================
    c.execute("""
    CREATE TABLE IF NOT EXISTS salary_structure (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER UNIQUE,
        basic REAL DEFAULT 0,
        hra REAL DEFAULT 0,
        da REAL DEFAULT 0,
        ta REAL DEFAULT 0,
        medical REAL DEFAULT 0,
        special REAL DEFAULT 0,
        bonus REAL DEFAULT 0,
        updated_at TEXT,
        FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
    )
    """)

    # =====================================================
    # SALARY HISTORY (FINAL VERSION)
    # =====================================================
    c.execute("""
CREATE TABLE IF NOT EXISTS salary_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    employee_id INTEGER NOT NULL,

    month TEXT,

    gross REAL DEFAULT 0,

    loan_emi REAL DEFAULT 0,
    manual_loan_cut REAL DEFAULT 0,

    net_pay REAL DEFAULT 0,

    paid_at TEXT,

    is_deleted INTEGER DEFAULT 0,

    created_at TEXT DEFAULT (datetime('now')),

    UNIQUE(employee_id, month),

    FOREIGN KEY(employee_id)
    REFERENCES employees(id)
    ON DELETE CASCADE
)
""")

    # ---------------- FEES ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS student_fees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        code TEXT,
        title TEXT,
        amount REAL,
        frequency TEXT,
        due_date TEXT,
        status TEXT DEFAULT 'pending',
        concession REAL DEFAULT 0,
        notes TEXT,
        created_at TEXT DEFAULT (datetime('now')),
        FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_fee_id INTEGER,
        student_id INTEGER,
        amount REAL,
        mode TEXT,
        reference TEXT,
        paid_on TEXT DEFAULT (datetime('now')),
        cashier TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
    )
    """)

    # ---------------- DAILY EXPENSE ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS daily_expense (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exp_date TEXT,
        title TEXT,
        category TEXT,
        amount REAL,
        payment_mode TEXT,
        remarks TEXT,
        employee_id INTEGER,
        created_at TEXT DEFAULT (datetime('now'))
    )
    """)

    # ---------------- EMPLOYEE LOANS ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS employee_loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        loan_date TEXT NOT NULL,
        total_amount REAL DEFAULT 0,
        remaining_amount REAL DEFAULT 0,
        installment REAL DEFAULT 0,
        status TEXT DEFAULT 'ACTIVE',
        remarks TEXT,
        created_at TEXT DEFAULT (datetime('now')),
        FOREIGN KEY(employee_id) REFERENCES employees(id) ON DELETE CASCADE
    )
    """)

    # ---------------- CASH BOOK ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS cash_book (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entry_date TEXT NOT NULL,
        description TEXT,
        cash_in REAL DEFAULT 0,
        cash_out REAL DEFAULT 0,
        ref_type TEXT,
        ref_id INTEGER,
        created_at TEXT DEFAULT (datetime('now'))
    )
    """)

    # ---------------- BANK BOOK ----------------
    c.execute("""
    CREATE TABLE IF NOT EXISTS bank_book (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entry_date TEXT NOT NULL,
        description TEXT,
        credit REAL DEFAULT 0,
        debit REAL DEFAULT 0,
        ref_type TEXT,
        ref_id INTEGER,
        created_at TEXT DEFAULT (datetime('now'))
    )
    """)

    # ---------------- DEFAULT USERS ----------------
    c.executemany("""
    INSERT OR IGNORE INTO users
    (username,password,role,must_change,must_register_mobile)
    VALUES (?,?,?,?,?)
    """, [
        ("admin", "admin123", "admin", 1, 1),
        ("teacher1", "teacher123", "teacher", 1, 1)
    ])

    conn.commit()
    conn.close()

    print("✅ Database initialized successfully")


# =====================================================
# SAVE PHOTO
# =====================================================
def save_photo(src_path, entity_id):

    if not src_path or not os.path.exists(src_path):
        return ""

    ext = os.path.splitext(src_path)[1].lower()

    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        ext = ".jpg"

    dest = f"photos/{entity_id}{ext}"

    try:
        shutil.copy2(src_path, dest)
        return dest
    except:
        return ""


# =====================================================
# INIT DATABASE
# =====================================================
init_db()