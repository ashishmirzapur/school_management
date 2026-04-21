import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import tempfile, webbrowser

from database import get_connection

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors


class DailyExpensePage(ctk.CTkFrame):

    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback

        self.employee_map = {}
        self.last_category = None
        self.current_rows = []

        self.ensure_tables()
        self.build_form()
        self.build_filter()
        self.build_table()
        self.load_data()
        self.watch_category_change()

    # ======================================================
    # DATABASE TABLES
    # ======================================================
    def ensure_tables(self):
        conn = get_connection()
        c = conn.cursor()

        # DAILY EXPENSE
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

        # CASH BOOK
        c.execute("""
        CREATE TABLE IF NOT EXISTS cash_book (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_date TEXT,
            description TEXT,
            cash_in REAL DEFAULT 0,
            cash_out REAL DEFAULT 0,
            ref_type TEXT,
            ref_id INTEGER,
            created_at TEXT DEFAULT (datetime('now'))
        )
        """)

        # BANK BOOK
        c.execute("""
        CREATE TABLE IF NOT EXISTS bank_book (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_date TEXT,
            description TEXT,
            credit REAL DEFAULT 0,
            debit REAL DEFAULT 0,
            ref_type TEXT,
            ref_id INTEGER,
            created_at TEXT DEFAULT (datetime('now'))
        )
        """)

        conn.commit()
        conn.close()

    # ======================================================
    # EMPLOYEES
    # ======================================================
    def fetch_employees(self):
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id, full_name FROM employees WHERE status='Active'")
        rows = c.fetchall()
        conn.close()

        self.employee_map = {
            f"{name} (ID:{eid})": (eid, name)
            for eid, name in rows
        }
        return list(self.employee_map.keys())

    # ======================================================
    # FORM
    # ======================================================
    def build_form(self):
        f = ctk.CTkFrame(self, fg_color="#121225")
        f.pack(fill="x", padx=10, pady=10)

        r1 = ctk.CTkFrame(f)
        r1.pack(fill="x", pady=4)

        self.date = ctk.CTkEntry(r1, width=120)
        self.date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        self.title = ctk.CTkEntry(r1, width=180)

        self.category = ctk.CTkComboBox(
            r1,
            values=["Electricity", "Stationery", "Repair", "Transport", "Employee Advance", "Other"],
            width=160
        )
        self.category.set("Other")

        self.employee_combo = ctk.CTkComboBox(
            r1, values=self.fetch_employees(), width=220
        )
        self.employee_combo.set("Select Employee")
        self.employee_combo.pack_forget()

        self.amount = ctk.CTkEntry(r1, width=120)

        for lbl, w in [
            ("Date", self.date),
            ("Title", self.title),
            ("Category", self.category),
            ("Employee", self.employee_combo),
            ("Amount", self.amount),
        ]:
            ctk.CTkLabel(r1, text=lbl).pack(side="left", padx=(6, 2))
            w.pack(side="left", padx=4)

        r2 = ctk.CTkFrame(f)
        r2.pack(fill="x", pady=4)

        self.mode = ctk.CTkComboBox(r2, values=["Cash", "UPI", "Bank"], width=120)
        self.mode.set("Cash")

        self.remarks = ctk.CTkEntry(r2, width=320)

        ctk.CTkLabel(r2, text="Mode").pack(side="left", padx=(6, 2))
        self.mode.pack(side="left", padx=4)

        ctk.CTkLabel(r2, text="Remarks").pack(side="left", padx=(10, 2))
        self.remarks.pack(side="left", padx=4)

        ctk.CTkButton(
            r2, text="Add Expense",
            fg_color="#00c853",
            width=160,
            command=self.save_expense
        ).pack(side="left", padx=15)

    # ======================================================
    # CATEGORY WATCH
    # ======================================================
    def watch_category_change(self):
        current = self.category.get()
        if current != self.last_category:
            if current == "Employee Advance":
                self.employee_combo.pack(side="left", padx=4)
            else:
                self.employee_combo.pack_forget()
                self.employee_combo.set("Select Employee")
            self.last_category = current
        self.after(200, self.watch_category_change)

    # ======================================================
    # SAVE EXPENSE + LEDGER
    # ======================================================
    def save_expense(self):
        try:
            emp_id = None
            emp_name = ""

            if self.category.get() == "Employee Advance":
                emp_text = self.employee_combo.get()
                if emp_text not in self.employee_map:
                    messagebox.showerror("Error", "Please select employee")
                    return
                emp_id, emp_name = self.employee_map[emp_text]

            amount = float(self.amount.get())
            mode = self.mode.get().upper()
            today = self.date.get()

            conn = get_connection()
            c = conn.cursor()

            # DAILY EXPENSE
            c.execute("""
            INSERT INTO daily_expense
            (exp_date, title, category, amount, payment_mode, employee_id, remarks)
            VALUES (?,?,?,?,?,?,?)
            """, (
                today,
                self.title.get(),
                self.category.get(),
                amount,
                mode,
                emp_id,
                self.remarks.get()
            ))
            expense_id = c.lastrowid

            desc = f"Employee Advance: {emp_name}" if emp_id else f"Expense: {self.title.get()}"

            # LEDGER ENTRY
            if mode == "CASH":
                c.execute("""
                INSERT INTO cash_book
                (entry_date, description, cash_in, cash_out, ref_type, ref_id)
                VALUES (?,?,?,?,?,?)
                """, (today, desc, 0, amount, "EXPENSE", expense_id))
            else:
                c.execute("""
                INSERT INTO bank_book
                (entry_date, description, credit, debit, ref_type, ref_id)
                VALUES (?,?,?,?,?,?)
                """, (today, desc, 0, amount, "EXPENSE", expense_id))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Expense saved successfully")
            self.load_data()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ======================================================
    # FILTER
    # ======================================================
    def build_filter(self):
        f = ctk.CTkFrame(self, fg_color="#121225")
        f.pack(fill="x", padx=10, pady=5)

        self.from_date = ctk.CTkEntry(f, width=120)
        self.to_date = ctk.CTkEntry(f, width=120)

        self.from_date.insert(0, datetime.now().strftime("%Y-%m-01"))
        self.to_date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        for lbl, w in [("From", self.from_date), ("To", self.to_date)]:
            ctk.CTkLabel(f, text=lbl).pack(side="left", padx=5)
            w.pack(side="left", padx=5)

        ctk.CTkButton(f, text="Filter", command=self.load_data).pack(side="left", padx=10)
        ctk.CTkButton(f, text="PDF Print", fg_color="#3949ab", command=self.print_pdf).pack(side="left", padx=10)

    # ======================================================
    # TABLE
    # ======================================================
    def build_table(self):
        self.table = ctk.CTkScrollableFrame(self)
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

    def load_data(self):
        for w in self.table.winfo_children():
            w.destroy()

        headers = ["Date", "Title", "Category", "Amount", "Mode"]
        widths = [100, 260, 160, 120, 100]

        head = ctk.CTkFrame(self.table, fg_color="#1c1c3a")
        head.pack(fill="x")

        for h, w in zip(headers, widths):
            ctk.CTkLabel(head, text=h, width=w, font=("Arial", 12, "bold")).pack(side="left")

        conn = get_connection()
        c = conn.cursor()
        c.execute("""
        SELECT exp_date, title, category, amount, payment_mode
        FROM daily_expense
        WHERE exp_date BETWEEN ? AND ?
        ORDER BY exp_date
        """, (self.from_date.get(), self.to_date.get()))
        self.current_rows = c.fetchall()
        conn.close()

        for r in self.current_rows:
            row = ctk.CTkFrame(self.table, fg_color="#16162e")
            row.pack(fill="x", pady=2)
            for v, w in zip(r, widths):
                ctk.CTkLabel(row, text=v, width=w).pack(side="left")

    # ======================================================
    # PDF PRINT
    # ======================================================
    def print_pdf(self):
        if not self.current_rows:
            messagebox.showerror("Error", "No data to print")
            return

        file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        doc = SimpleDocTemplate(file.name, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("<b>Daily Expense Report</b>", styles["Title"]))
        elements.append(Spacer(1, 10))

        data = [["Date", "Title", "Category", "Amount", "Mode"]]
        total = 0

        for r in self.current_rows:
            data.append(list(r))
            total += r[3]

        data.append(["", "", "TOTAL", total, ""])

        table = Table(data, colWidths=[80, 180, 120, 80, 80])
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONT", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONT", (0, -1), (-1, -1), "Helvetica-Bold")
        ]))

        elements.append(table)
        doc.build(elements)
        webbrowser.open(file.name)
