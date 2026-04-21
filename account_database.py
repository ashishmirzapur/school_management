import sqlite3

DB_FILE = "students.db"


def init_account_database():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # =====================================================
    # DAILY EXPENSE
    # =====================================================
    c.execute("""
    CREATE TABLE IF NOT EXISTS daily_expense (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exp_date TEXT NOT NULL,
        title TEXT NOT NULL,
        category TEXT,
        amount REAL DEFAULT 0,
        payment_mode TEXT,
        remarks TEXT,
        employee_id INTEGER,
        created_at TEXT DEFAULT (datetime('now'))
    )
    """)

    # =====================================================
    # CASH BOOK
    # =====================================================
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

    # =====================================================
    # BANK BOOK
    # =====================================================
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

    # =====================================================
    # OPENING BALANCE
    # =====================================================
    c.execute("""
    CREATE TABLE IF NOT EXISTS opening_balance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_type TEXT UNIQUE,      -- CASH / BANK
        amount REAL DEFAULT 0,
        updated_on TEXT DEFAULT (datetime('now'))
    )
    """)

    # Default opening balance rows
    c.executemany("""
        INSERT OR IGNORE INTO opening_balance (account_type, amount)
        VALUES (?,?)
    """, [
        ("CASH", 0),
        ("BANK", 0)
    ])

    # =====================================================
    # EMPLOYEE LOANS / ADVANCE (VERY IMPORTANT)
    # =====================================================
    c.execute("""
    CREATE TABLE IF NOT EXISTS employee_loans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        loan_date TEXT NOT NULL,
        total_amount REAL DEFAULT 0,
        remaining_amount REAL DEFAULT 0,
        installment REAL DEFAULT 0,
        status TEXT DEFAULT 'ACTIVE',
        created_at TEXT DEFAULT (datetime('now'))
    )
    """)

    # =====================================================
    # PROFIT & LOSS
    # =====================================================
    c.execute("""
    CREATE TABLE IF NOT EXISTS profit_loss (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        period TEXT,                   -- e.g. 2025-04
        total_income REAL DEFAULT 0,
        total_expense REAL DEFAULT 0,
        net_profit REAL DEFAULT 0,
        generated_on TEXT DEFAULT (datetime('now'))
    )
    """)

    conn.commit()
    conn.close()

    print("✅ Account database initialized successfully (FINAL & ERROR FREE)")


# =====================================================
# AUTO RUN
# =====================================================
if __name__ == "__main__":
    init_account_database()
