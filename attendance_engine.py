# attendance_engine.py
"""
Attendance Engine
- Utilities to fetch attendance counts from students.db (attendance table)
- Designed to be imported by salary_calculator.py or UI code
- Works with attendance table schema used earlier:
    attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        attendance_date TEXT,   -- YYYY-MM-DD
        status TEXT,            -- Present / Absent / Half  (case-insensitive handling)
        note TEXT,
        marked_at TEXT
    )
- DB file assumed: students.db (same as the rest of your project)
"""

import sqlite3
from datetime import datetime, date, timedelta
from typing import Tuple, Dict, List

DB_FILE = "students.db"


def _normalize_status(s: str) -> str:
    if not s:
        return ""
    s = s.strip().lower()
    if s in ("present", "p"):
        return "Present"
    if s in ("half", "half-day", "half day", "h"):
        return "Half"
    if s in ("absent", "a"):
        return "Absent"
    # fallback: return title-cased
    return s.title()


def get_attendance_counts(employee_id: int, month_str: str) -> Dict[str, int]:
    """
    Returns counts dict for the given employee and month.
    month_str format: "YYYY-MM"
    Result: {"present": int, "half": int, "absent": int, "total_records": int}
    """
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    out = {"present": 0, "half": 0, "absent": 0, "total_records": 0}
    try:
        # fetch rows where month matches
        c.execute("""
            SELECT status FROM attendance
            WHERE employee_id=? AND substr(attendance_date,1,7)=?
        """, (employee_id, month_str))
        rows = c.fetchall()
        for r in rows:
            st = _normalize_status(r[0])
            out["total_records"] += 1
            if st == "Present":
                out["present"] += 1
            elif st == "Half":
                out["half"] += 1
            elif st == "Absent":
                out["absent"] += 1
            else:
                # unknown values treat as absent-safe fallback (do nothing)
                pass
    finally:
        conn.close()
    return out


def get_attendance_for_date(employee_id: int, target_date: str) -> Dict[str, str]:
    """
    Get attendance record for a specific employee on a date (YYYY-MM-DD).
    Returns dict: {"status": "Present"/"Half"/"Absent"/"", "note": str, "marked_at": str, "id": int or None}
    """
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("""
            SELECT id, status, note, marked_at FROM attendance
            WHERE employee_id=? AND attendance_date=?
            LIMIT 1
        """, (employee_id, target_date))
        row = c.fetchone()
        if not row:
            return {"id": None, "status": "", "note": "", "marked_at": ""}
        return {"id": row[0], "status": _normalize_status(row[1]), "note": row[2] or "", "marked_at": row[3] or ""}
    finally:
        conn.close()


def get_all_employees_month_counts(month_str: str, limit: int = None) -> Dict[int, Dict[str, int]]:
    """
    Returns mapping: employee_db_id -> counts dict (present/half/absent/total_records)
    Useful for bulk salary generation.
    If limit provided, limit number of employees processed (for performance).
    """
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    out = {}
    try:
        # first fetch employee ids from employees table
        q = "SELECT id FROM employees ORDER BY id"
        if limit:
            q += f" LIMIT {int(limit)}"
        c.execute(q)
        emp_rows = c.fetchall()
        emp_ids = [r[0] for r in emp_rows]

        for eid in emp_ids:
            out[eid] = get_attendance_counts(eid, month_str)
    finally:
        conn.close()
    return out


def compute_working_days(month_str: str, include_weekends: bool = False, holidays: List[str] = None) -> int:
    """
    Compute number of working days in the given month (YYYY-MM).
    - include_weekends: if True, count all days; if False, exclude Saturdays & Sundays.
    - holidays: optional list of dates in 'YYYY-MM-DD' to exclude.
    Returns integer days.
    """
    if holidays is None:
        holidays = []
    # parse month
    try:
        start = datetime.strptime(month_str + "-01", "%Y-%m-%d").date()
    except Exception:
        raise ValueError("month_str must be YYYY-MM")

    # find end of month
    def _last_day_of_month(d: date) -> date:
        nxt = d.replace(day=28) + timedelta(days=4)  # this will be in next month
        return nxt - timedelta(days=nxt.day)

    end = _last_day_of_month(start)
    cur = start
    count = 0
    while cur <= end:
        if not include_weekends:
            if cur.weekday() >= 5:  # 5=Saturday,6=Sunday
                cur = cur + timedelta(days=1)
                continue
        if cur.strftime("%Y-%m-%d") in holidays:
            cur = cur + timedelta(days=1)
            continue
        count += 1
        cur = cur + timedelta(days=1)
    return count


# -------------------------
# Small demo / smoke-test when run directly
# -------------------------
if __name__ == "__main__":
    print("Attendance Engine self-test")
    # example usage (make sure students.db exists and attendance table present)
    test_emp = 1
    test_month = datetime.now().strftime("%Y-%m")
    try:
        counts = get_attendance_counts(test_emp, test_month)
        print(f"Employee {test_emp} counts for {test_month}:", counts)
    except Exception as e:
        print("Error (likely missing DB/table):", e)

    # compute working days example
    print("Working days this month (exclude weekends):", compute_working_days(test_month, include_weekends=False))
