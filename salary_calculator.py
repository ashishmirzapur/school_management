import sqlite3
from decimal import Decimal
from typing import Dict
from datetime import datetime
import calendar

from salary_structure import (
    get_structure_for_employee,
    compute_gross_from_components,
)
from attendance_engine import get_attendance_counts

DB_FILE = "students.db"


# =================================================
# EMI (DISPLAY ONLY – NO AUTO DEDUCT)
# =================================================
def get_employee_total_emi(employee_id: int) -> Decimal:
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    c.execute("""
        SELECT IFNULL(SUM(
            CASE
                WHEN remaining_amount < installment
                THEN remaining_amount
                ELSE installment
            END
        ),0)
        FROM employee_loans
        WHERE employee_id=? AND status='ACTIVE'
    """, (employee_id,))

    amt = c.fetchone()[0]
    conn.close()

    return Decimal(str(amt)).quantize(Decimal("0.01"))


# =================================================
# MAIN SALARY CALCULATION (NO HIDDEN DEDUCTION)
# =================================================
def compute_employee_salary(
    employee_id: int,
    month_str: str,
    fine: Decimal = Decimal("0"),
    pf_rate: Decimal = Decimal("0"),
    esi_rate: Decimal = Decimal("0"),
    tds_rate: Decimal = Decimal("0"),
) -> Dict[str, Decimal]:

    # -------- SAFE DECIMAL CONVERSION --------
    fine = Decimal(str(fine or 0))
    pf_rate = Decimal(str(pf_rate or 0))
    esi_rate = Decimal(str(esi_rate or 0))
    tds_rate = Decimal(str(tds_rate or 0))

    # -------- SALARY STRUCTURE --------
    structure = get_structure_for_employee(employee_id)
    full_basic = Decimal(str(structure["basic"]))
    full_gross = Decimal(str(compute_gross_from_components(structure)))

    # -------- ATTENDANCE --------
    att = get_attendance_counts(employee_id, month_str)
    present = Decimal(att.get("present", 0))
    half = Decimal(att.get("half", 0))
    absent = Decimal(att.get("absent", 0))

    # -------- WORKING DAYS --------
    y, m = map(int, month_str.split("-"))
    working_days = Decimal(calendar.monthrange(y, m)[1])

    paid_days = present + (half * Decimal("0.5"))
    attendance_ratio = (paid_days / working_days) if working_days > 0 else Decimal("0")

    earned_basic = (full_basic * attendance_ratio).quantize(Decimal("0.01"))
    earned_gross = (full_gross * attendance_ratio).quantize(Decimal("0.01"))

    # -------- STATUTORY DEDUCTIONS --------
    pf = (earned_basic * pf_rate / Decimal("100")).quantize(Decimal("0.01"))
    esi = (earned_gross * esi_rate / Decimal("100")).quantize(Decimal("0.01"))
    tds = (earned_gross * tds_rate / Decimal("100")).quantize(Decimal("0.01"))

    # -------- LOAN EMI (INFO ONLY) --------
    loan_emi = get_employee_total_emi(employee_id)

    total_deductions = (pf + esi + tds + fine).quantize(Decimal("0.01"))

    # -------- NET SALARY --------
    net_salary = (earned_gross - total_deductions).quantize(Decimal("0.01"))
    if net_salary < 0:
        net_salary = Decimal("0.00")

    return {
        "basic": earned_basic,
        "gross": earned_gross,
        "working_days": working_days,
        "present": present,
        "half": half,
        "absent": absent,
        "paid_days": paid_days,
        "attendance_ratio": attendance_ratio,
        "pf": pf,
        "esi": esi,
        "tds": tds,
        "loan_emi": loan_emi,   # display only
        "fine": fine,
        "total_deductions": total_deductions,
        "net_salary": net_salary,
    }


# =================================================
# TEST (OPTIONAL)
# =================================================
if __name__ == "__main__":
    result = compute_employee_salary(
        employee_id=1,
        month_str=datetime.now().strftime("%Y-%m"),
        pf_rate=0,
        esi_rate=0,
        tds_rate=0,
        fine=0
    )

    for k, v in result.items():
        print(f"{k}: {v}")
