import customtkinter as ctk
import sqlite3
from datetime import datetime
import tempfile, webbrowser   # new

DB_FILE = "students.db"


class ProfitLossPage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback

        self.build_filters()
        self.build_table()

        # last result cache (print ke liye)
        self.last_result = None

    # ============ FILTERS ============
    def build_filters(self):
        f = ctk.CTkFrame(self, fg_color="#121225")
        f.pack(fill="x", padx=10, pady=10)

        # Mode
        self.mode = ctk.CTkComboBox(
            f, values=["Monthly", "Yearly"], width=120,
            command=self.on_mode_change
        )
        self.mode.set("Monthly")
        self.mode.pack(side="left", padx=5)

        # Dynamic container for year/month controls
        self.period_frame = ctk.CTkFrame(f, fg_color="transparent")
        self.period_frame.pack(side="left", padx=10)

        # Initial controls as Monthly
        self.build_monthly_controls()

        ctk.CTkButton(
            f,
            text="Generate P & L",
            fg_color="#2196f3",
            command=self.generate_pl,
        ).pack(side="left", padx=15)

        ctk.CTkButton(
            f,
            text="Print P & L",
            fg_color="#4caf50",
            command=self.print_pl,
        ).pack(side="left", padx=5)

        # Back button optional
        if self.back_callback:
            ctk.CTkButton(
                f,
                text="Back",
                fg_color="#333355",
                command=self.back_callback,
            ).pack(side="right", padx=10)

    def clear_period_controls(self):
        for w in self.period_frame.winfo_children():
            w.destroy()

    def build_monthly_controls(self):
        self.clear_period_controls()
        this_year = datetime.now().year
        years = [str(y) for y in range(this_year - 5, this_year + 1)]

        self.year_cb = ctk.CTkComboBox(
            self.period_frame, values=years, width=100
        )
        self.year_cb.set(str(this_year))
        self.year_cb.pack(side="left", padx=5)

        self.month_cb = ctk.CTkComboBox(
            self.period_frame,
            values=[
                "01","02","03","04","05","06",
                "07","08","09","10","11","12"
            ],
            width=80,
        )
        self.month_cb.set(datetime.now().strftime("%m"))
        self.month_cb.pack(side="left", padx=5)

    def build_yearly_controls(self):
        self.clear_period_controls()
        this_year = datetime.now().year
        years = [str(y) for y in range(this_year - 5, this_year + 1)]

        self.year_cb = ctk.CTkComboBox(
            self.period_frame, values=years, width=100
        )
        self.year_cb.set(str(this_year))
        self.year_cb.pack(side="left", padx=5)

    def on_mode_change(self, _value):
        mode = self.mode.get()
        if mode == "Monthly":
            self.build_monthly_controls()
        else:
            self.build_yearly_controls()

    # ============ TABLE UI ============
    def build_table(self):
        self.table = ctk.CTkFrame(self, fg_color="#0f0f1f")
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

    def clear_table(self):
        for w in self.table.winfo_children():
            w.destroy()

    # ============ GENERATE P&L ============
    def generate_pl(self):
        mode = self.mode.get()
        year = int(self.year_cb.get())

        if mode == "Monthly":
            month = int(self.month_cb.get())
            period_start = f"{year}-{month:02d}-01"
            if month == 12:
                period_end = f"{year+1}-01-01"
            else:
                period_end = f"{year}-{month+1:02d}-01"
            period_label = f"{year}-{month:02d}"
            period_key = period_label + "-M"
        else:  # Yearly
            period_start = f"{year}-01-01"
            period_end = f"{year+1}-01-01"
            period_label = str(year)
            period_key = period_label + "-Y"

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        # Income from payments
        c.execute(
            """
            SELECT IFNULL(SUM(amount),0)
            FROM payments
            WHERE date(paid_on) >= date(?)
              AND date(paid_on) < date(?)
            """,
            (period_start, period_end),
        )
        total_income = float(c.fetchone()[0] or 0)

        # Expense from daily_expense
        c.execute(
            """
            SELECT IFNULL(SUM(amount),0)
            FROM daily_expense
            WHERE date(exp_date) >= date(?)
              AND date(exp_date) < date(?)
            """,
            (period_start, period_end),
        )
        total_expense = float(c.fetchone()[0] or 0)

        net_profit = total_income - total_expense

        # Save snapshot
        c.execute(
            """
            INSERT INTO profit_loss (period, total_income, total_expense, net_profit)
            VALUES (?,?,?,?)
            """,
            (period_key, total_income, total_expense, net_profit),
        )
        conn.commit()
        conn.close()

        # cache last result for printing
        self.last_result = {
            "mode": mode,
            "period_label": period_label,
            "period_key": period_key,
            "income": total_income,
            "expense": total_expense,
            "net": net_profit,
        }

        # ---- UI ----
        self.clear_table()

        card = ctk.CTkFrame(self.table, fg_color="#121225", corner_radius=20)
        card.pack(pady=40, padx=100, fill="x")

        ctk.CTkLabel(
            card,
            text=f"Profit & Loss ({mode}) - {period_label}",
            font=("Montserrat", 28, "bold"),
            text_color="#FFD700",
        ).pack(pady=(20, 10))

        row1 = ctk.CTkFrame(card, fg_color="transparent")
        row1.pack(pady=10, padx=40, fill="x")

        ctk.CTkLabel(
            row1, text="Total Income", width=200,
            anchor="w", font=("Arial", 16)
        ).pack(side="left")
        ctk.CTkLabel(
            row1, text=f"₹ {total_income:.2f}",
            width=200, anchor="e",
            font=("Arial", 18, "bold"),
            text_color="#00e676",
        ).pack(side="right")

        row2 = ctk.CTkFrame(card, fg_color="transparent")
        row2.pack(pady=10, padx=40, fill="x")

        ctk.CTkLabel(
            row2, text="Total Expense", width=200,
            anchor="w", font=("Arial", 16)
        ).pack(side="left")
        ctk.CTkLabel(
            row2, text=f"₹ {total_expense:.2f}",
            width=200, anchor="e",
            font=("Arial", 18, "bold"),
            text_color="#ff5252",
        ).pack(side="right")

        ctk.CTkFrame(card, height=2, fg_color="#333355").pack(
            fill="x", padx=40, pady=10
        )

        row3 = ctk.CTkFrame(card, fg_color="transparent")
        row3.pack(pady=(0, 25), padx=40, fill="x")

        ctk.CTkLabel(
            row3, text="Net Profit",
            width=200, anchor="w",
            font=("Arial", 18, "bold")
        ).pack(side="left")

        color = "#00e676" if net_profit >= 0 else "#ff5252"
        ctk.CTkLabel(
            row3, text=f"₹ {net_profit:.2f}",
            width=200, anchor="e",
            font=("Arial", 20, "bold"),
            text_color=color,
        ).pack(side="right")

    # ============ PRINT P&L ============
    def print_pl(self):
        if not self.last_result:
            # pehle generate karao
            self.generate_pl()
            if not self.last_result:
                return

        r = self.last_result
        mode = r["mode"]
        period_label = r["period_label"]
        income = r["income"]
        expense = r["expense"]
        net = r["net"]

        color = "green" if net >= 0 else "red"

        html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Profit & Loss {period_label}</title>
<style>
body{{font-family:Arial;margin:20px;}}
h2{{text-align:center;}}
table{{width:60%;margin:0 auto;border-collapse:collapse;font-size:14px;}}
th,td{{border:1px solid #333;padding:8px;}}
th{{background:#f2f2f2;text-align:left;}}
.total-income{{color:#00a000;font-weight:bold;}}
.total-expense{{color:#d00000;font-weight:bold;}}
.net-profit{{color:{color};font-weight:bold;}}
</style>
</head>
<body onload="window.print()">
<h2>Profit & Loss ({mode}) - {period_label}</h2>
<table>
<tr><th>Head</th><th>Amount (₹)</th></tr>
<tr><td>Total Income</td><td class="total-income">{income:.2f}</td></tr>
<tr><td>Total Expense</td><td class="total-expense">{expense:.2f}</td></tr>
<tr><td>Net Profit</td><td class="net-profit">{net:.2f}</td></tr>
</table>
</body>
</html>
"""

        with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as f:
            f.write(html.encode("utf-8"))
            webbrowser.open(f.name)
