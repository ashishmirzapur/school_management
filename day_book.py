import customtkinter as ctk
import sqlite3
from datetime import datetime, date
import tempfile, webbrowser

DB_FILE = "students.db"


class DayBookPage(ctk.CTkFrame):

    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback

        self.build_filters()
        self.build_table()
        self.load_data()

    # ================= DATE PICKER =================
    def open_date_picker(self, target_entry):
        today = date.today()
        year, month = today.year, today.month

        win = ctk.CTkToplevel(self)
        win.title("Select Date")
        win.grab_set()
        win.configure(fg_color="#121225")

        ctk.CTkLabel(
            win, text=f"{year}-{month:02d}",
            font=("Arial", 14, "bold")
        ).pack(pady=5)

        frame = ctk.CTkFrame(win, fg_color="#121225")
        frame.pack(padx=10, pady=10)

        days = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
        for i, d in enumerate(days):
            ctk.CTkLabel(frame, text=d, width=40).grid(row=0, column=i)

        first = date(year, month, 1)
        start = (first.weekday() + 1) % 7
        next_m = date(year + (month == 12), (month % 12) + 1, 1)
        total_days = (next_m - first).days

        r, c = 1, start
        for d in range(1, total_days + 1):
            d_str = f"{year}-{month:02d}-{d:02d}"

            def pick(v=d_str):
                target_entry.delete(0, "end")
                target_entry.insert(0, v)
                win.destroy()

            ctk.CTkButton(frame, text=d, width=40, command=pick)\
                .grid(row=r, column=c, padx=1, pady=1)

            c += 1
            if c > 6:
                c = 0
                r += 1

    # ================= FILTER =================
    def build_filters(self):
        f = ctk.CTkFrame(self, fg_color="#121225")
        f.pack(fill="x", padx=10, pady=10)

        today = datetime.now().strftime("%Y-%m-%d")

        self.date_from = ctk.CTkEntry(f, width=120)
        self.date_from.insert(0, today)

        self.date_to = ctk.CTkEntry(f, width=120)
        self.date_to.insert(0, today)

        for txt, ent in [("From", self.date_from), ("To", self.date_to)]:
            ctk.CTkLabel(f, text=txt).pack(side="left", padx=5)
            ent.pack(side="left")
            ctk.CTkButton(
                f, text="📅", width=30,
                command=lambda e=ent: self.open_date_picker(e)
            ).pack(side="left", padx=5)

        ctk.CTkButton(
            f, text="Load Day Book",
            fg_color="#2196f3",
            command=self.load_data
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            f, text="Print Day Book",
            fg_color="#4caf50",
            command=self.print_day_book
        ).pack(side="right", padx=5)

    # ================= TABLE =================
    def build_table(self):
        self.table = ctk.CTkScrollableFrame(self)
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

    # ================= LOAD DATA =================
    def load_data(self):
        for w in self.table.winfo_children():
            w.destroy()

        headers = ["Date", "Particular", "Debit (₹)", "Credit (₹)", "Source"]
        widths = [120, 420, 140, 140, 160]

        head = ctk.CTkFrame(self.table, fg_color="#1c1c3a")
        head.pack(fill="x")

        for h, w in zip(headers, widths):
            ctk.CTkLabel(
                head, text=h, width=w,
                font=("Arial", 12, "bold")
            ).pack(side="left")

        data = self.fetch_daybook_data()
        self.last_loaded_data = data

        self.total_debit = 0
        self.total_credit = 0

        for d in data:
            row = ctk.CTkFrame(self.table, fg_color="#16162e")
            row.pack(fill="x", pady=2)

            for v, w in zip(d, widths):
                ctk.CTkLabel(row, text=v, width=w).pack(side="left")

            self.total_debit += d[2]
            self.total_credit += d[3]

        total = ctk.CTkFrame(self.table, fg_color="#263238")
        total.pack(fill="x", pady=6)

        ctk.CTkLabel(total, text="TOTAL", width=540,
                     font=("Arial", 12, "bold")).pack(side="left")

        ctk.CTkLabel(total, text=f"{self.total_debit:.2f}",
                     width=140, text_color="#ff5252",
                     font=("Arial", 12, "bold")).pack(side="left")

        ctk.CTkLabel(total, text=f"{self.total_credit:.2f}",
                     width=140, text_color="#00e676",
                     font=("Arial", 12, "bold")).pack(side="left")

        ctk.CTkLabel(total, text="", width=160).pack(side="left")

    # ================= FETCH DAY BOOK (FINAL) =================
    def fetch_daybook_data(self):
        frm, to = self.date_from.get(), self.date_to.get()
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        data = []

        # -------- CASH BOOK --------
        c.execute("""
        SELECT entry_date, description, cash_in, cash_out
        FROM cash_book
        WHERE date(entry_date) BETWEEN ? AND ?
        """, (frm, to))

        for d, desc, cin, cout in c.fetchall():
            if cin and cin > 0:
                data.append((d, desc, float(cin), 0.0, "Cash"))
            if cout and cout > 0:
                data.append((d, desc, 0.0, float(cout), "Cash"))

        # -------- BANK BOOK --------
        c.execute("""
        SELECT entry_date, description, credit, debit
        FROM bank_book
        WHERE date(entry_date) BETWEEN ? AND ?
        """, (frm, to))

        for d, desc, cr, dr in c.fetchall():
            if cr and cr > 0:
                data.append((d, desc, float(cr), 0.0, "Bank"))
            if dr and dr > 0:
                data.append((d, desc, 0.0, float(dr), "Bank"))

        conn.close()
        data.sort(key=lambda x: x[0])
        return data

    # ================= PRINT =================
    def print_day_book(self):
        data = self.last_loaded_data
        frm, to = self.date_from.get(), self.date_to.get()

        rows = ""
        for d in data:
            rows += f"""
            <tr>
            <td>{d[0]}</td><td>{d[1]}</td>
            <td align='right'>{d[2]:.2f}</td>
            <td align='right'>{d[3]:.2f}</td>
            <td>{d[4]}</td>
            </tr>
            """

        html = f"""
        <html><body onload="window.print()">
        <h2 align="center">Day Book ({frm} to {to})</h2>
        <table border="1" width="100%" cellspacing="0">
        <tr>
        <th>Date</th><th>Particular</th>
        <th>Debit</th><th>Credit</th><th>Source</th>
        </tr>
        {rows}
        <tr style="font-weight:bold">
        <td colspan="2">TOTAL</td>
        <td align="right">{self.total_debit:.2f}</td>
        <td align="right">{self.total_credit:.2f}</td>
        <td></td>
        </tr>
        </table>
        </body></html>
        """

        f = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
        f.write(html.encode())
        f.close()
        webbrowser.open(f.name)
