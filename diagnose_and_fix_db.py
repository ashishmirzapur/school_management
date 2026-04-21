# diagnose_and_fix_db.py - Diagnose NoneType error and fix data/schema
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "students.db"

def diagnose_and_fix():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Check if key tables exist and have data
    tables_check = {
        'students': "SELECT COUNT(*) FROM students",
        'fee_structures': "SELECT COUNT(*) FROM fee_structures",
        'fee_items': "SELECT COUNT(*) FROM fee_items",
        'student_fees': "SELECT COUNT(*) FROM student_fees",
        'fee_assignments': "SELECT COUNT(*) FROM fee_assignments"
    }

    issues = []
    for table, query in tables_check.items():
        try:
            c.execute(query)
            count = c.fetchone()[0]  # This could fail if table missing
            print(f"{table}: {count} rows")
            if count == 0:
                issues.append(f"{table} is empty")
        except sqlite3.OperationalError as e:
            issues.append(f"{table} missing: {e}")

    if issues:
        print("Issues found:", issues)
    else:
        print("All tables populated - error likely in app code handling empty results.")

    # Fix: Add sample data if empty (prevents NoneType on fetchone())
    # Students
    c.execute("SELECT COUNT(*) FROM students")
    if c.fetchone()[0] == 0:
        sample_students = [
            ("ADM2025120915349", "Kartik Kushwaha", "9", "A", "9876543210"),
            ("ADM2025120915350", "Sample Student 2", "10", "B", "9876543211"),
        ]
        c.executemany(
            "INSERT INTO students (admission_no, name, class, section, phone) VALUES (?, ?, ?, ?, ?)",
            sample_students
        )
        print("Added sample students.")

    # Fee Structures
    c.execute("SELECT COUNT(*) FROM fee_structures")
    if c.fetchone()[0] == 0:
        sample_structs = [
            ("Monthly", "Standard Monthly Fee Structure", 12000.0),
            ("Quarterly", "Quarterly Payment Plan", 3000.0 * 4),
            ("Annual", "Full Year Fee", 24000.0),
        ]
        c.executemany(
            "INSERT INTO fee_structures (name, description, annual_amount) VALUES (?, ?, ?)",
            sample_structs
        )
        print("Added sample fee structures.")

    # Fee Items
    c.execute("SELECT COUNT(*) FROM fee_items")
    if c.fetchone()[0] == 0:
        sample_items = [
            ("TUI", "Tuition Fee", "Monthly tuition for core subjects", 1000.0),
            ("LIB", "Library Fee", "Annual library access and resources", 500.0),
            ("ACT", "Activity Fee", "Sports and extracurriculars", 200.0),
        ]
        c.executemany(
            "INSERT INTO fee_items (code, title, description, amount) VALUES (?, ?, ?, ?)",
            sample_items
        )
        print("Added sample fee items.")

    # Link structures to items (structure_lines)
    c.execute("SELECT COUNT(*) FROM structure_lines")
    if c.fetchone()[0] == 0:
        # Get structure and item IDs
        c.execute("SELECT id FROM fee_structures WHERE name='Monthly'")
        struct_id = c.fetchone()[0] if c.fetchone() else 1  # Fallback
        c.execute("SELECT id FROM fee_items WHERE code='TUI'")
        item_id = c.fetchone()[0] if c.fetchone() else 1
        c.execute(
            "INSERT INTO structure_lines (structure_id, fee_item_id, frequency) VALUES (?, ?, 'monthly')",
            (struct_id, item_id)
        )
        print("Added sample structure lines.")

    # Fee Assignments (for students)
    c.execute("SELECT COUNT(*) FROM fee_assignments")
    if c.fetchone()[0] == 0:
        c.execute("SELECT id FROM students WHERE admission_no='ADM2025120915349'")
        student_id = c.fetchone()[0] if c.fetchone() else 1
        c.execute(
            "INSERT INTO fee_assignments (student_id, structure_name, due_date, assigned_on) "
            "VALUES (?, 'Monthly', '2025-12-31', ?)",
            (student_id, datetime.now().isoformat())
        )
        print("Added sample fee assignments.")

    # Student Fees (with status to prevent prior errors)
    c.execute("SELECT COUNT(*) FROM student_fees")
    if c.fetchone()[0] == 0:
        c.execute("SELECT id FROM students WHERE admission_no='ADM2025120915349'")
        student_id = c.fetchone()[0] if c.fetchone() else 1
        sample_fees = [
            (student_id, "TUI", "Tuition Dec 2025", 1000.0, "2025-12-31", "pending"),
            (student_id, "LIB", "Library Dec 2025", 500.0, "2025-12-31", "pending"),
        ]
        c.executemany(
            "INSERT INTO student_fees (student_id, code, title, amount, due_date, status) VALUES (?, ?, ?, ?, ?, ?)",
            sample_fees
        )
        print("Added sample student fees with status.")

    # Commit and close
    conn.commit()
    conn.close()
    print("DB fixed with sample data. Restart app and try 'Fee Structures' again.")

if __name__ == "__main__":
    diagnose_and_fix()