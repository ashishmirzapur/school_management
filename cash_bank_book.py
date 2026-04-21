import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import sqlite3
from datetime import datetime
import tempfile, os, webbrowser

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from openpyxl import Workbook

DB_FILE = "students.db"


# ======================================================
# CASH / BANK BOOK PAGE
# ======================================================
class CashBankBookPage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.pack(fill="both", expand=True)

        self.back_callback = back_callback
        self.widths = [110, 320, 100, 100, 120]

        self.cash_col = self.bank_col = "particular"
        self.cash_date = self.bank_date = "date"

        self.detect_columns()
        self.build_header()
        self.build_tables()
        self.load_books()

    # --------------------------------------------------
    def detect_columns(self):
        def detect(table):
            con = sqlite3.connect(DB_FILE)
            cur = con.cursor()
            cur.execute(f"PRAGMA table_info({table})")
            cols = [c[1] for c in cur.fetchall()]
            con.close()

            text = next((c for c in cols if c.lower() in
                        ("particular", "particulars", "description")), cols[1])
            date = next((c for c in cols if "date" in c.lower()), cols[0])
            return text, date

        self.cash_col, self.cash_date = detect("cash_book")
        self.bank_col, self.bank_date = detect("bank_book")

    # --------------------------------------------------
    def build_header(self):
        header = ctk.CTkFrame(self, fg_color="#121225", corner_radius=10)
        header.pack(fill="x", padx=12, pady=10)

        today = datetime.now().strftime("%Y-%m-%d")

        row1 = ctk.CTkFrame(header, fg_color="transparent")
        row1.pack(fill="x", pady=4)

        self.frm = ctk.CTkEntry(row1, width=140)
        self.frm.insert(0, today)
        self.to = ctk.CTkEntry(row1, width=140)
        self.to.insert(0, today)

        ctk.CTkLabel(row1, text="From").pack(side="left", padx=6)
        self.frm.pack(side="left", padx=6)
        ctk.CTkLabel(row1, text="To").pack(side="left", padx=6)
        self.to.pack(side="left", padx=6)

        ctk.CTkButton(row1, text="Load",
                      fg_color="#1e88e5",
                      command=self.load_books).pack(side="left", padx=10)

        row2 = ctk.CTkFrame(header, fg_color="transparent")
        row2.pack(fill="x", pady=4)

        ctk.CTkButton(row2, text="Contra Entry",
                      fg_color="#26a69a",
                      command=self.open_contra).pack(side="left", padx=4)

        ctk.CTkButton(row2, text="Cash PDF",
                      command=lambda: self.export_pdf("cash")).pack(side="left", padx=4)
        ctk.CTkButton(row2, text="Bank PDF",
                      command=lambda: self.export_pdf("bank")).pack(side="left", padx=4)

        ctk.CTkButton(row2, text="Cash Excel",
                      command=lambda: self.export_excel("cash")).pack(side="left", padx=4)
        ctk.CTkButton(row2, text="Bank Excel",
                      command=lambda: self.export_excel("bank")).pack(side="left", padx=4)

        if self.back_callback:
            ctk.CTkButton(row2, text="⬅ Back",
                          command=self.back_callback).pack(side="right", padx=6)

    # --------------------------------------------------
    def build_tables(self):
        body = ctk.CTkFrame(self, fg_color="#0f0f1f", height=560)
        body.pack(fill="both", expand=True, padx=10, pady=6)
        body.pack_propagate(False)
        body.grid_columnconfigure((0, 1), weight=1)

        self.cash_box, self.cash_table = self.create_ledger(body, "CASH BOOK")
        self.bank_box, self.bank_table = self.create_ledger(body, "BANK BOOK")

        self.cash_box.grid(row=0, column=0, sticky="nsew", padx=6)
        self.bank_box.grid(row=0, column=1, sticky="nsew", padx=6)

        # FOOTERS
        self.cash_footer = ctk.CTkLabel(
            body, text="", anchor="w",
            font=("Montserrat", 13, "bold"),
            text_color="#ffd54f"
        )
        self.bank_footer = ctk.CTkLabel(
            body, text="", anchor="w",
            font=("Montserrat", 13, "bold"),
            text_color="#ffd54f"
        )

        self.cash_footer.grid(row=1, column=0, sticky="ew", padx=10, pady=6)
        self.bank_footer.grid(row=1, column=1, sticky="ew", padx=10, pady=6)

    # --------------------------------------------------
    def create_ledger(self, parent, title):
        box = ctk.CTkFrame(parent, fg_color="#121225",
                           corner_radius=12, height=540)
        box.pack_propagate(False)

        canvas = tk.Canvas(box, bg="#121225", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        vbar = tk.Scrollbar(box, orient="vertical", command=canvas.yview)
        hbar = tk.Scrollbar(box, orient="horizontal", command=canvas.xview)
        vbar.pack(side="right", fill="y")
        hbar.pack(side="bottom", fill="x")

        canvas.configure(yscrollcommand=vbar.set,
                         xscrollcommand=hbar.set)

        inner = ctk.CTkFrame(canvas, fg_color="#121225")
        canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        ctk.CTkLabel(inner, text=title,
                     font=("Montserrat", 15, "bold"),
                     text_color="#4fc3f7").pack(anchor="w", padx=12, pady=6)

        head = ctk.CTkFrame(inner, fg_color="#1c1c3a")
        head.pack(fill="x", padx=8)

        for h, w in zip(["Date", "Particular", "Debit", "Credit", "Balance"], self.widths):
            ctk.CTkLabel(head, text=h, width=w).pack(side="left")

        table = ctk.CTkFrame(inner, fg_color="#121225")
        table.pack(fill="x", padx=8, pady=4)
        return box, table

    # --------------------------------------------------
    def load_books(self):
        self.fill(self.cash_table, "cash")
        self.fill(self.bank_table, "bank")

        cdr, ccr, cbal = self.calculate_totals("cash")
        bdr, bcr, bbal = self.calculate_totals("bank")

        self.cash_footer.configure(
            text=f"TOTAL  Debit: ₹{cdr:,.2f}    Credit: ₹{ccr:,.2f}    Closing Balance: ₹{cbal:,.2f}"
        )
        self.bank_footer.configure(
            text=f"TOTAL  Debit: ₹{bdr:,.2f}    Credit: ₹{bcr:,.2f}    Closing Balance: ₹{bbal:,.2f}"
        )

    def fetch_data(self, book):
        con = sqlite3.connect(DB_FILE)
        cur = con.cursor()
        frm, to = self.frm.get(), self.to.get()

        if book == "cash":
            cur.execute(
                f"SELECT {self.cash_date},{self.cash_col},cash_out,cash_in "
                f"FROM cash_book WHERE date({self.cash_date}) BETWEEN ? AND ? "
                f"ORDER BY date({self.cash_date})",
                (frm, to))
        else:
            cur.execute(
                f"SELECT {self.bank_date},{self.bank_col},debit,credit "
                f"FROM bank_book WHERE date({self.bank_date}) BETWEEN ? AND ? "
                f"ORDER BY date({self.bank_date})",
                (frm, to))

        rows = cur.fetchall()
        con.close()
        return rows

    def calculate_totals(self, book):
        total_dr = total_cr = bal = 0
        for _, _, dr, cr in self.fetch_data(book):
            dr, cr = float(dr or 0), float(cr or 0)
            total_dr += dr
            total_cr += cr
            bal += (cr - dr) if book == "cash" else (dr - cr)
        return total_dr, total_cr, bal

    def fill(self, table, book):
        for w in table.winfo_children():
            w.destroy()

        bal = 0
        for d, p, dr, cr in self.fetch_data(book):
            dr, cr = float(dr or 0), float(cr or 0)
            bal += (cr - dr) if book == "cash" else (dr - cr)

            row = ctk.CTkFrame(table, fg_color="#16162e")
            row.pack(fill="x", pady=1)

            for v, w in zip([d, p, dr or "", cr or "", f"{bal:.2f}"], self.widths):
                ctk.CTkLabel(row, text=v, width=w, anchor="w").pack(side="left")

    # --------------------------------------------------
    def export_pdf(self, book):
        rows = self.fetch_data(book)
        file = tempfile.mktemp(suffix=".pdf")

        data = [["Date", "Particular", "Debit", "Credit", "Balance"]]
        bal = 0

        for d, p, dr, cr in rows:
            dr, cr = float(dr or 0), float(cr or 0)
            bal += (cr - dr) if book == "cash" else (dr - cr)
            data.append([d, p, dr, cr, f"{bal:.2f}"])

        doc = SimpleDocTemplate(file, pagesize=A4)
        table = Table(data)
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue)
        ]))

        doc.build([
            Paragraph(book.upper() + " BOOK",
                      getSampleStyleSheet()["Heading1"]),
            table
        ])
        webbrowser.open(file)

    def export_excel(self, book):
        wb = Workbook()
        ws = wb.active
        ws.append(["Date", "Particular", "Debit", "Credit", "Balance"])

        bal = 0
        for d, p, dr, cr in self.fetch_data(book):
            dr, cr = float(dr or 0), float(cr or 0)
            bal += (cr - dr) if book == "cash" else (dr - cr)
            ws.append([d, p, dr, cr, bal])

        file = tempfile.mktemp(suffix=".xlsx")
        wb.save(file)
        os.startfile(file)

    # --------------------------------------------------
    def open_contra(self):
        win = ctk.CTkToplevel(self)
        win.title("Contra Entry")
        win.geometry("420x320")
        win.grab_set()

        ContraEntry(win, self.load_books).pack(
            fill="both", expand=True, padx=10, pady=10)


# ======================================================
# CONTRA ENTRY
# ======================================================
class ContraEntry(ctk.CTkFrame):
    def __init__(self, parent, refresh):
        super().__init__(parent, fg_color="#121225")
        self.refresh = refresh

        ctk.CTkLabel(self, text="Contra Entry",
                     font=("Montserrat", 16, "bold")).pack(pady=10)

        self.date = ctk.CTkEntry(self)
        self.date.insert(0, datetime.now().strftime("%Y-%m-%d"))

        self.type = ctk.CTkComboBox(
            self, values=["Cash → Bank", "Bank → Cash"], state="readonly")
        self.type.set("Cash → Bank")

        self.amount = ctk.CTkEntry(self, placeholder_text="Amount")

        for w in (self.date, self.type, self.amount):
            w.pack(pady=6, padx=20, fill="x")

        ctk.CTkButton(self, text="Save Contra",
                      fg_color="#00c853",
                      command=self.save).pack(pady=14)

    def save(self):
        try:
            amt = float(self.amount.get())
            if amt <= 0:
                raise ValueError("Invalid amount")

            con = sqlite3.connect(DB_FILE)
            cur = con.cursor()
            d = self.date.get()
            desc = "[CONTRA] Transfer"

            if self.type.get() == "Cash → Bank":
                cur.execute("INSERT INTO cash_book VALUES (NULL,?,?,?,?)",
                            (d, desc, amt, 0))
                cur.execute("INSERT INTO bank_book VALUES (NULL,?,?,?,?)",
                            (d, desc, amt, 0))
            else:
                cur.execute("INSERT INTO bank_book VALUES (NULL,?,?,?,?)",
                            (d, desc, 0, amt))
                cur.execute("INSERT INTO cash_book VALUES (NULL,?,?,?,?)",
                            (d, desc, 0, amt))

            con.commit()
            con.close()
            self.refresh()
            self.master.destroy()

        except Exception as e:
            messagebox.showerror("Contra Error", str(e))


# ======================================================
# TEST
# ======================================================
if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    root = tk.Tk()
    root.geometry("1400x750")
    root.title("Cash / Bank Book")
    CashBankBookPage(root)
    root.mainloop()
