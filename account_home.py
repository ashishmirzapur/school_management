# ===============================
#   ACCOUNT HOME (DASHBOARD)
# ===============================

import customtkinter as ctk
import tkinter.messagebox as messagebox

from day_book import DayBookPage  # Day Book screen
from cash_bank_book import CashBankBookPage  # Cash / Bank Book screen
from profit_loss_page import ProfitLossPage  # Profit & Loss screen

# Daily Expense screen import (safe)
try:
    from daily_expense import DailyExpensePage
except ImportError as e:
    print("DailyExpensePage import failed:", e)
    DailyExpensePage = None


class AccountHome(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.build_ui()

    # ===============================
    # SAFE CLEAR CONTENT
    # ===============================
    def clear_content(self):
        for widget in self.winfo_children():
            try:
                widget.pack_forget()
            except Exception:
                try:
                    widget.grid_forget()
                except Exception:
                    pass

    # ===============================
    # MAIN UI
    # ===============================
    def build_ui(self):
        self.clear_content()

        # ---------- HEADER ----------
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=20)

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="Back to Dashboard",
                font=("Arial", 16),
                fg_color="#333355",
                command=self.back_callback,
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="ACCOUNTS MANAGEMENT",
            font=("Montserrat", 36, "bold"),
            text_color="#FFD700",
        ).pack(side="left", padx=20)

        # ---------- CARDS GRID ----------
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=40, pady=30)

        cards = [
            (
                "Daily Expense",
                self.open_expense,
                "Enter and manage daily school expenses",
                "#ff6f00",
            ),
            (
                "Day Book",
                self.open_daybook,
                "Complete daily income & expense summary",
                "#00d4ff",
            ),
            (
                "Cash / Bank Book",
                self.open_cash_bank,
                "Track cash balance & bank transactions",
                "#00ff88",
            ),
            (
                "Profit & Loss",
                self.open_profit_loss,
                "Monthly / Yearly profit & loss reports",
                "#e53935",
            ),
        ]

        for i, (title, cmd, desc, color) in enumerate(cards):
            if i % 2 == 0:
                row = ctk.CTkFrame(grid, fg_color="transparent")
                row.pack(pady=15, fill="x")

            card = ctk.CTkFrame(
                row,
                width=500,
                height=200,
                corner_radius=20,
                fg_color="#1a1a2e",
                border_width=2,
                border_color=color,
            )
            card.pack(side="left", padx=30, expand=True, fill="both")
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Montserrat", 28, "bold"),
                text_color=color,
            ).pack(pady=(25, 10))

            ctk.CTkLabel(
                card,
                text=desc,
                font=("Arial", 14),
                text_color="#cccccc",
                wraplength=420,
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                card,
                text="OPEN",
                width=180,
                height=50,
                fg_color=color,
                hover_color=color,
                font=("Arial", 18, "bold"),
                command=cmd,
            ).pack(pady=(0, 25))

    # ===============================
    # OPEN MODULES
    # ===============================
    def open_expense(self):
        self.clear_content()
        if DailyExpensePage:
            try:
                page = DailyExpensePage(self, back_callback=self.build_ui)
                page.pack(fill="both", expand=True)
            except Exception as e:
                messagebox.showerror(
                    "Error", f"Daily Expense screen open nahi ho payi:\n{e}"
                )
        else:
            messagebox.showinfo(
                "Daily Expense",
                "daily_expense.py ya DailyExpensePage class nahi mili.",
            )

    def open_daybook(self):
        self.clear_content()
        try:
            page = DayBookPage(self, back_callback=self.build_ui)
            page.pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror(
                "Error", f"Day Book screen open nahi ho payi:\n{e}"
            )

    def open_cash_bank(self):
        self.clear_content()
        try:
            page = CashBankBookPage(self, back_callback=self.build_ui)
            page.pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror(
                "Error", f"Cash / Bank Book screen open nahi ho payi:\n{e}"
            )

    def open_profit_loss(self):
        self.clear_content()
        try:
            page = ProfitLossPage(self, back_callback=self.build_ui)
            page.pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror(
                "Error", f"Profit & Loss screen open nahi ho payi:\n{e}"
            )
