import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from datetime import datetime
from decimal import Decimal

from salary_calculator import compute_employee_salary
from SalaryHistory import SalaryHistory

DB_FILE = "students.db"


class SalaryUI(ctk.CTkFrame):

    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0e0f15")
        self.back_callback = back_callback

        self.selected_emp_id = None
        self.last_calc = None

        self.manual_deduction = Decimal("0")
        self.total_advance = Decimal("0")
        self.recovered_till_now = Decimal("0")

        self.emp_map = {}

        self.build_header()
        self.build_controls()
        self.build_attendance_panel()
        self.build_advance_panel()
        self.build_deduction_panel()
        self.build_summary()
        self.load_employees()

    # =====================================================
    # HEADER
    # =====================================================
    def build_header(self):
        f = ctk.CTkFrame(self, fg_color="transparent")
        f.pack(fill="x", padx=12, pady=10)

        if self.back_callback:
            ctk.CTkButton(
                f, text="← Back",
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            f,
            text="EMPLOYEE SALARY (PROFESSIONAL)",
            font=("Montserrat", 22, "bold"),
            text_color="#00e4ff"
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            f, text="Salary History",
            command=self.open_salary_history
        ).pack(side="right", padx=10)

    # =====================================================
    # CONTROLS
    # =====================================================
    def build_controls(self):
        f = ctk.CTkFrame(self, fg_color="#121317")
        f.pack(fill="x", padx=12)

        ctk.CTkLabel(f, text="Employee").grid(row=0, column=0)
        self.emp_combo = ctk.CTkComboBox(
            f, width=320, values=[], command=self.on_emp_select
        )
        self.emp_combo.grid(row=0, column=1, padx=6)

        ctk.CTkLabel(f, text="Month").grid(row=0, column=2)
        self.month_entry = ctk.CTkEntry(f, width=120)
        self.month_entry.grid(row=0, column=3)
        self.month_entry.insert(0, datetime.now().strftime("%Y-%m"))

        self.basic_entry = self.row(f, 1, "Basic")
        self.fine_entry = self.row(f, 1, "Fine", col=2, default="0")
        self.pf_entry = self.row(f, 2, "PF %", default="12")
        self.esi_entry = self.row(f, 2, "ESI %", col=2, default="0.75")
        self.tds_entry = self.row(f, 3, "TDS %", default="0")

        btn = ctk.CTkFrame(f, fg_color="transparent")
        btn.grid(row=4, column=0, columnspan=5, pady=8)

        ctk.CTkButton(
            btn, text="Load Attendance",
            command=self.load_attendance
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn, text="Calculate Salary",
            command=self.calculate
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn, text="Save Salary",
            fg_color="#2ecc71",
            command=self.save_salary
        ).pack(side="left", padx=5)

    def row(self, parent, r, text, col=0, default=""):
        ctk.CTkLabel(parent, text=text).grid(row=r, column=col)
        e = ctk.CTkEntry(parent, width=150)
        e.grid(row=r, column=col + 1, padx=6)
        if default:
            e.insert(0, default)
        return e

    # =====================================================
    # ATTENDANCE
    # =====================================================
    def build_attendance_panel(self):
        f = ctk.CTkFrame(self, fg_color="#0f1220")
        f.pack(fill="x", padx=12, pady=4)

        self.lbl_att = ctk.CTkLabel(f, text="Attendance: -")
        self.lbl_att.pack(anchor="w", padx=10)

    def load_attendance(self):
        if not self.selected_emp_id:
            return
        r = compute_employee_salary(
            self.selected_emp_id,
            self.month_entry.get()
        )
        self.lbl_att.configure(
            text=f"Attendance → Present:{r['present']} | "
                 f"Half:{r['half']} | Absent:{r['absent']}"
        )

    # =====================================================
    # ADVANCE INFO
    # =====================================================
    def build_advance_panel(self):
        f = ctk.CTkFrame(self, fg_color="#14182a")
        f.pack(fill="x", padx=12)

        self.lbl_adv = ctk.CTkLabel(f, text="Advance / Loan Given: -")
        self.lbl_adv.pack(anchor="w", padx=10)

        self.lbl_recovered = ctk.CTkLabel(f, text="Recovered Till Now: -")
        self.lbl_recovered.pack(anchor="w", padx=10)

        self.lbl_balance = ctk.CTkLabel(
            f, text="Remaining Balance: -",
            text_color="#ff9800"
        )
        self.lbl_balance.pack(anchor="w", padx=10)

    def load_advance_info(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        c.execute("""
            SELECT IFNULL(SUM(amount),0)
            FROM daily_expense
            WHERE category='Employee Advance'
              AND employee_id=?
        """, (self.selected_emp_id,))
        self.total_advance = Decimal(str(c.fetchone()[0]))

        c.execute("""
            SELECT IFNULL(SUM(manual_loan_cut),0)
            FROM salary_history
            WHERE employee_id=?
              AND IFNULL(is_deleted,0)=0
        """, (self.selected_emp_id,))
        self.recovered_till_now = Decimal(str(c.fetchone()[0]))

        conn.close()
        self.update_advance_labels()

    def update_advance_labels(self):
        balance = (
            self.total_advance
            - self.recovered_till_now
            - self.manual_deduction
        )
        if balance < 0:
            balance = Decimal("0")

        self.lbl_adv.configure(
            text=f"Advance / Loan Given: ₹ {self.total_advance}"
        )
        self.lbl_recovered.configure(
            text=f"Recovered Till Now: ₹ {self.recovered_till_now}"
        )
        self.lbl_balance.configure(
            text=f"Remaining Balance: ₹ {balance}"
        )

    # =====================================================
    # MANUAL DEDUCTION
    # =====================================================
    def build_deduction_panel(self):
        f = ctk.CTkFrame(self, fg_color="#1a1f35")
        f.pack(fill="x", padx=12, pady=6)

        ctk.CTkLabel(
            f, text="Advance / Loan Deduction (Manual)",
            text_color="#ff9800"
        ).grid(row=0, column=0, padx=6)

        self.deduct_entry = ctk.CTkEntry(f, width=150)
        self.deduct_entry.grid(row=0, column=1, padx=6)
        self.deduct_entry.insert(0, "0")

        ctk.CTkButton(
            f, text="Apply Deduction",
            fg_color="#ff5722",
            command=self.apply_manual_deduction
        ).grid(row=0, column=2, padx=6)

    def apply_manual_deduction(self):
        try:
            amt = Decimal(self.deduct_entry.get())
            if amt <= 0:
                raise ValueError

            self.manual_deduction = amt
            self.update_net_salary()
            self.update_advance_labels()

            messagebox.showinfo(
                "Deduction Applied",
                f"₹ {amt} advance recovery applied"
            )
        except:
            messagebox.showerror(
                "Invalid Amount",
                "Enter valid deduction amount"
            )

    # =====================================================
    # SUMMARY
    # =====================================================
    def build_summary(self):
        f = ctk.CTkFrame(self, fg_color="#0f1220")
        f.pack(fill="x", padx=12)

        self.lbl_net = ctk.CTkLabel(
            f, text="Net Salary: -",
            font=("Arial", 18, "bold")
        )
        self.lbl_net.pack(anchor="w", padx=10)

    # =====================================================
    # DATA
    # =====================================================
    def load_employees(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id, full_name, salary FROM employees")
        rows = c.fetchall()
        conn.close()

        self.emp_map = {
            f"{r[1]} (ID:{r[0]})": (r[0], r[2])
            for r in rows
        }
        self.emp_combo.configure(values=list(self.emp_map.keys()))

    def on_emp_select(self, value):
        self.selected_emp_id, sal = self.emp_map[value]

        self.basic_entry.delete(0, "end")
        self.basic_entry.insert(0, sal or 0)

        self.manual_deduction = Decimal("0")
        self.deduct_entry.delete(0, "end")
        self.deduct_entry.insert(0, "0")

        self.load_advance_info()

    # =====================================================
    # CALCULATION
    # =====================================================
    def calculate(self):
        if not self.selected_emp_id:
            return

        self.last_calc = compute_employee_salary(
            self.selected_emp_id,
            self.month_entry.get(),
            fine=Decimal(self.fine_entry.get()),
            pf_rate=Decimal(self.pf_entry.get()),
            esi_rate=Decimal(self.esi_entry.get()),
            tds_rate=Decimal(self.tds_entry.get())
        )
        self.update_net_salary()

    def update_net_salary(self):
        if not self.last_calc:
            return

        net = Decimal(self.last_calc["net_salary"]) - self.manual_deduction
        if net < 0:
            net = Decimal("0")

        self.lbl_net.configure(text=f"Net Salary: ₹ {net}")

    # =====================================================
    # SAVE
    # =====================================================
    def save_salary(self):
        if not self.last_calc:
            messagebox.showerror("Error", "Calculate salary first")
            return

        net = Decimal(self.last_calc["net_salary"]) - self.manual_deduction
        if net < 0:
            net = Decimal("0")

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        c.execute("""
            INSERT INTO salary_history
            (employee_id, month, gross,
             loan_emi, manual_loan_cut,
             net_pay, paid_at)
            VALUES (?,?,?,?,?,?,?)
        """, (
            self.selected_emp_id,
            self.month_entry.get(),
            float(self.last_calc["gross"]),
            float(self.last_calc["loan_emi"]),
            float(self.manual_deduction),
            float(net),
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        conn.commit()
        conn.close()

        self.manual_deduction = Decimal("0")
        self.deduct_entry.delete(0, "end")
        self.deduct_entry.insert(0, "0")

        self.load_advance_info()
        messagebox.showinfo("Saved", "Salary saved successfully")

    # =====================================================
    def open_salary_history(self):
        SalaryHistory(self).pack(fill="both", expand=True)


# =====================================================
if __name__ == "__main__":
    app = ctk.CTk()
    app.geometry("1200x750")
    SalaryUI(app).pack(fill="both", expand=True)
    app.mainloop()
