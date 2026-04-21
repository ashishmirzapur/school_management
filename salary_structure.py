# salary_structure.py
"""
Salary Structure module
- Stores per-employee salary components in students.db
- Uses decimal.Decimal for monetary precision
- Provides helpers to get/set default/company structure and employee overrides
"""

import sqlite3
import decimal
from typing import Dict, Optional

DB_FILE = "students.db"
decimal.getcontext().prec = 10

# Default company-wide structure (fallback)
DEFAULT_STRUCTURE = {
    "basic": decimal.Decimal("0.00"),
    "hra": decimal.Decimal("0.00"),
    "da": decimal.Decimal("0.00"),
    "ta": decimal.Decimal("0.00"),
    "medical": decimal.Decimal("0.00"),
    "special": decimal.Decimal("0.00"),
    "bonus": decimal.Decimal("0.00")
}

def to_decimal(v) -> decimal.Decimal:
    try:
        return decimal.Decimal(str(v))
    except Exception:
        return decimal.Decimal("0.00")

def ensure_table():
    """Create salary_structure table if missing."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # store components as separate columns for clarity & easy queries
    c.execute("""
    CREATE TABLE IF NOT EXISTS salary_structure (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER UNIQUE,   -- DB id from employees table; NULL means company default row if needed
        basic REAL DEFAULT 0.0,
        hra REAL DEFAULT 0.0,
        da REAL DEFAULT 0.0,
        ta REAL DEFAULT 0.0,
        medical REAL DEFAULT 0.0,
        special REAL DEFAULT 0.0,
        bonus REAL DEFAULT 0.0,
        updated_at TEXT
    )
    """)
    conn.commit()
    conn.close()

def set_structure_for_employee(employee_id: int, components: Dict[str, float]) -> None:
    """
    Insert or update salary structure for a given employee_id.
    components keys can include: basic, hra, da, ta, medical, special, bonus
    """
    ensure_table()
    comp = {k: to_decimal(components.get(k, DEFAULT_STRUCTURE[k])) for k in DEFAULT_STRUCTURE}
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Upsert logic: try update; if no row affected then insert
    try:
        c.execute("""
            UPDATE salary_structure
            SET basic=?, hra=?, da=?, ta=?, medical=?, special=?, bonus=?, updated_at=?
            WHERE employee_id=?
        """, (
            float(comp["basic"]), float(comp["hra"]), float(comp["da"]),
            float(comp["ta"]), float(comp["medical"]), float(comp["special"]),
            float(comp["bonus"]), 
            __now_timestamp(), employee_id
        ))
        if c.rowcount == 0:
            c.execute("""
                INSERT INTO salary_structure
                (employee_id, basic, hra, da, ta, medical, special, bonus, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                employee_id, float(comp["basic"]), float(comp["hra"]), float(comp["da"]),
                float(comp["ta"]), float(comp["medical"]), float(comp["special"]),
                float(comp["bonus"]), __now_timestamp()
            ))
        conn.commit()
    finally:
        conn.close()

def get_structure_for_employee(employee_id: int) -> Dict[str, decimal.Decimal]:
    """
    Auto-load BASIC from employees.salary if not set in salary_structure
    """
    ensure_table()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    try:
        # 1️⃣ Get salary structure (if exists)
        c.execute("""
            SELECT basic, hra, da, ta, medical, special, bonus
            FROM salary_structure
            WHERE employee_id=?
        """, (employee_id,))
        row = c.fetchone()

        # 2️⃣ Get basic salary from employees table
        c.execute("SELECT salary FROM employees WHERE id=?", (employee_id,))
        emp = c.fetchone()
        employee_basic = to_decimal(emp[0]) if emp and emp[0] else decimal.Decimal("0.00")

        # 3️⃣ If structure exists → return it
        if row:
            return {
                "basic": to_decimal(row[0]) or employee_basic,
                "hra": to_decimal(row[1]),
                "da": to_decimal(row[2]),
                "ta": to_decimal(row[3]),
                "medical": to_decimal(row[4]),
                "special": to_decimal(row[5]),
                "bonus": to_decimal(row[6])
            }

        # 4️⃣ If NOT exists → AUTO create with basic salary
        auto_structure = {
            "basic": employee_basic,
            "hra": decimal.Decimal("0.00"),
            "da": decimal.Decimal("0.00"),
            "ta": decimal.Decimal("0.00"),
            "medical": decimal.Decimal("0.00"),
            "special": decimal.Decimal("0.00"),
            "bonus": decimal.Decimal("0.00")
        }

        set_structure_for_employee(employee_id, auto_structure)
        return auto_structure

    finally:
        conn.close()

    """
    Return salary components for employee_id.
    If not found, returns DEFAULT_STRUCTURE (as decimals).
    """
    ensure_table()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("""
            SELECT basic, hra, da, ta, medical, special, bonus
            FROM salary_structure
            WHERE employee_id=?
        """, (employee_id,))
        row = c.fetchone()
        if not row:
            # attempt to fetch company's default row (employee_id IS NULL) if present
            c.execute("""
                SELECT basic, hra, da, ta, medical, special, bonus
                FROM salary_structure
                WHERE employee_id IS NULL
                LIMIT 1
            """)
            prow = c.fetchone()
            if prow:
                vals = [to_decimal(x) for x in prow]
                return dict(zip(DEFAULT_STRUCTURE.keys(), vals))
            # fallback to hard-coded default
            return dict(DEFAULT_STRUCTURE)
        return {
            "basic": to_decimal(row[0]),
            "hra": to_decimal(row[1]),
            "da": to_decimal(row[2]),
            "ta": to_decimal(row[3]),
            "medical": to_decimal(row[4]),
            "special": to_decimal(row[5]),
            "bonus": to_decimal(row[6])
        }
    finally:
        conn.close()

def delete_structure_for_employee(employee_id: int) -> None:
    """Delete the salary structure row for given employee_id."""
    ensure_table()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("DELETE FROM salary_structure WHERE employee_id=?", (employee_id,))
        conn.commit()
    finally:
        conn.close()

def get_all_structures(limit: int = 500) -> Dict[int, Dict[str, decimal.Decimal]]:
    """
    Returns a dict mapping employee_id -> components dict for many rows.
    Useful for bulk operations.
    """
    ensure_table()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    out = {}
    try:
        c.execute("""
            SELECT employee_id, basic, hra, da, ta, medical, special, bonus
            FROM salary_structure
            WHERE employee_id IS NOT NULL
            LIMIT ?
        """, (limit,))
        rows = c.fetchall()
        for r in rows:
            eid = r[0]
            out[eid] = {
                "basic": to_decimal(r[1]),
                "hra": to_decimal(r[2]),
                "da": to_decimal(r[3]),
                "ta": to_decimal(r[4]),
                "medical": to_decimal(r[5]),
                "special": to_decimal(r[6]),
                "bonus": to_decimal(r[7])
            }
    finally:
        conn.close()
    return out

def compute_gross_from_components(components: Dict[str, decimal.Decimal]) -> decimal.Decimal:
    """
    Sum all earning components (basic + hra + da + ta + medical + special + bonus)
    components values must be Decimal (or convertible)
    """
    total = decimal.Decimal("0.00")
    for k in DEFAULT_STRUCTURE.keys():
        total += to_decimal(components.get(k, decimal.Decimal("0.00")))
    # round to 2 decimal places
    return total.quantize(decimal.Decimal("0.01"))

def compute_per_day_from_gross(gross: decimal.Decimal, days_in_month: int = 30) -> decimal.Decimal:
    """Return per-day rate (gross / days_in_month) with 2 decimal places"""
    if days_in_month <= 0:
        days_in_month = 30
    per_day = to_decimal(gross) / to_decimal(days_in_month)
    return per_day.quantize(decimal.Decimal("0.01"))

def __now_timestamp():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# -------------------------
# Quick demo / test when run standalone
# -------------------------
if __name__ == "__main__":
    # basic smoke-test
    print("Running salary_structure self-test...")
    ensure_table()

    # set a demo structure for employee_id 1
    demo = {
        "basic": "25000",
        "hra": "5000",
        "da": "2000",
        "ta": "800",
        "medical": "500",
        "special": "300",
        "bonus": "0"
    }
    print("Setting structure for employee 1:", demo)
    set_structure_for_employee(1, demo)

    s = get_structure_for_employee(1)
    print("Fetched structure for employee 1:", s)

    gross = compute_gross_from_components(s)
    per_day = compute_per_day_from_gross(gross, days_in_month=30)
    print("Gross:", gross, "Per day:", per_day)
