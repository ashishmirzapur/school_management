# fees_database.py – FULL ADVANCED FEES SYSTEM (Option B) - UPDATED + SHARED DB

import sqlite3
from datetime import datetime

# IMPORTANT: use common DB module
from database import get_connection   # yahi se students.db ka connection aayega


def init_fees_db():
    conn = get_connection()
    c = conn.cursor()

    print("\n🚀 Initializing FULL Advanced Fee Database...\n")

    # ----------------------------
    # STUDENTS TABLE
    # (optional: agar already database.py me hai to ye block hata sakte ho)
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            class TEXT NOT NULL,
            section TEXT NOT NULL,
            phone TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # ----------------------------
    # FEE ITEMS MASTER
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS fee_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL CHECK(amount > 0),
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # ----------------------------
    # FEE STRUCTURES
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS fee_structures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    # ----------------------------
    # STRUCTURE LINES (item mapping)
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS structure_lines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            structure_id INTEGER NOT NULL,
            fee_item_id INTEGER NOT NULL,
            frequency TEXT NOT NULL CHECK(
                frequency IN ('monthly','quarterly','halfyearly','yearly','one-time')
            ),
            FOREIGN KEY(structure_id) REFERENCES fee_structures(id) ON DELETE CASCADE,
            FOREIGN KEY(fee_item_id) REFERENCES fee_items(id) ON DELETE CASCADE,
            UNIQUE(structure_id, fee_item_id, frequency)
        )
    """)

    # ----------------------------
    # STUDENT FEES GENERATED
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS student_fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            code TEXT NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            frequency TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT DEFAULT 'pending'
                CHECK(status IN ('pending','paid','waived')),
            concession REAL DEFAULT 0,
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)

    # ----------------------------
    # PAYMENTS
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_fee_id INTEGER,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            mode TEXT NOT NULL CHECK(mode IN ('Cash','UPI','Card','Cheque')),
            reference TEXT,
            paid_on TEXT DEFAULT (datetime('now')),
            note TEXT,
            cashier TEXT DEFAULT 'System',
            FOREIGN KEY(student_fee_id) REFERENCES student_fees(id) ON DELETE SET NULL,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)

    # ----------------------------
    # FEE ASSIGNMENTS
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS fee_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            structure_name TEXT NOT NULL,
            assigned_on TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)

    # ----------------------------
    # ADJUSTMENTS
    # ----------------------------
    c.execute("""
        CREATE TABLE IF NOT EXISTS fee_adjustments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            cycle TEXT NOT NULL,
            adj_type TEXT NOT NULL CHECK(
                adj_type IN ('Concession','Additional','Deduction')
            ),
            amount REAL NOT NULL,
            remark TEXT,
            effective_date TEXT NOT NULL,
            created_on TEXT DEFAULT (datetime('now')),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)

    # ----------------------------
    # DEFAULT DATA (IF EMPTY)
    # ----------------------------

    # 1) Default fee_items
    c.execute("SELECT COUNT(*) FROM fee_items")
    if c.fetchone()[0] == 0:
        fee_items = [
            ("TUI", "Tuition Fee", "Class Tuition", 500),
            ("LIB", "Library Fee", "Library Facilities", 100),
            ("COM", "Computer Fee", "Computer Lab", 200),
        ]
        c.executemany(
            "INSERT INTO fee_items (code,title,description,amount) VALUES (?,?,?,?)",
            fee_items,
        )
        print("✔ Default Fee Items Added")

    # 2) Default fee_structures
    c.execute("SELECT COUNT(*) FROM fee_structures")
    if c.fetchone()[0] == 0:
        structs = [
            ("Monthly Plan", "Standard Monthly School Fee"),
            ("Quarterly Plan", "Quarterly Fee Structure"),
        ]
        c.executemany(
            "INSERT INTO fee_structures (name,description) VALUES (?,?)",
            structs,
        )
        print("✔ Default Fee Structures Added")

       # 3) Default structure_lines if empty
    c.execute("SELECT COUNT(*) FROM structure_lines")
    if c.fetchone()[0] == 0:
        # example: Monthly Plan defaults
        c.execute("SELECT id FROM fee_structures WHERE name='Monthly Plan'")
        monthly_row = c.fetchone()
        if monthly_row:
            monthly_id = monthly_row[0]
            c.execute("SELECT id FROM fee_items WHERE code='TUI'")
            tui_row = c.fetchone()
            c.execute("SELECT id FROM fee_items WHERE code='LIB'")
            lib_row = c.fetchone()

            structure_lines = []
            if tui_row:
                structure_lines.append((monthly_id, tui_row[0], "monthly"))
            if lib_row:
                structure_lines.append((monthly_id, lib_row[0], "monthly"))

            if structure_lines:
                c.executemany(
                    "INSERT OR IGNORE INTO structure_lines "
                    "(structure_id,fee_item_id,frequency) VALUES (?,?,?)",
                    structure_lines,
                )
                print("✔ Default Structure Lines Added")


    conn.commit()
    conn.close()
    print("\n🎉 Advanced Fees DB Setup Completed Successfully!\n")


if __name__ == "__main__":
    init_fees_db()
