# ===============================
#   FEES HOME (DASHBOARD)
#   AccountHome Style + Scroll Fix
# ===============================

import customtkinter as ctk
import tkinter.messagebox as messagebox
import sqlite3

from fees_items import FeeItems
from fees_structure import FeeStructures
from fees_assign import FeeAssign
from fees_collect import FeeCollect
from fees_report import FeesReport
from fees_database import init_fees_db


class FeesHome(ctk.CTkFrame):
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
        header.pack(fill="x", padx=30, pady=(20, 10))

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="Back to Dashboard",
                font=("Arial", 16),
                fg_color="#333355",
                hover_color="#444466",
                command=self.back_callback,
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="FEES MANAGEMENT",
            font=("Montserrat", 36, "bold"),
            text_color="#00d4ff",
        ).pack(side="left", padx=20)

        # ---------- SCROLLABLE CONTENT ----------
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#333355",
            scrollbar_button_hover_color="#555588",
        )
        scroll.pack(fill="both", expand=True, padx=40, pady=(0, 30))

        # ---------- CARDS GRID ----------
        cards = [
            (
                "Collect Fees",
                self.open_collect,
                "Collect student fees and generate receipt",
                "#00ff88",
            ),
            (
                "Fee Items",
                self.open_items,
                "Create and manage fee heads/items",
                "#ff6f00",
            ),
            (
                "Fee Structures",
                self.open_structures,
                "Create class-wise fee structures",
                "#00d4ff",
            ),
            (
                "Assign Fees",
                self.open_assign,
                "Assign fee structures to students",
                "#ffd700",
            ),
            (
                "Fees Reports",
                self.open_reports,
                "Collection, due & defaulter reports",
                "#e53935",
            ),
            (
                "Initialize Fee DB",
                self.init_tables,
                "Create & verify fee database tables",
                "#9c27b0",
            ),
        ]

        for i, (title, cmd, desc, color) in enumerate(cards):
            if i % 2 == 0:
                row = ctk.CTkFrame(scroll, fg_color="transparent")
                row.pack(pady=12, fill="x")

            card = ctk.CTkFrame(
                row,
                width=500,
                height=180,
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
                font=("Montserrat", 26, "bold"),
                text_color=color,
            ).pack(pady=(22, 8))

            ctk.CTkLabel(
                card,
                text=desc,
                font=("Arial", 14),
                text_color="#cccccc",
                wraplength=420,
            ).pack(pady=(0, 18))

            ctk.CTkButton(
                card,
                text="OPEN",
                width=180,
                height=48,
                fg_color=color,
                hover_color=color,
                font=("Arial", 17, "bold"),
                command=cmd,
            ).pack(pady=(0, 22))

    # ===============================
    # OPEN MODULES
    # ===============================
    def open_items(self):
        self._open_page(FeeItems)

    def open_structures(self):
        self._open_page(FeeStructures)

    def open_assign(self):
        self._open_page(FeeAssign)

    def open_collect(self):
        self._open_page(FeeCollect)

    def open_reports(self):
        self._open_page(FeesReport)

    def _open_page(self, PageClass):
        self.clear_content()
        try:
            page = PageClass(self, back_callback=self.build_ui)
            page.pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ===============================
    # INIT DATABASE
    # ===============================
    def init_tables(self):
        try:
            init_fees_db()

            conn = sqlite3.connect("students.db")
            cur = conn.cursor()
            cur.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name IN (
                    'fee_items','fee_structures','structure_lines',
                    'student_fees','payments'
                )
            """)
            tables = [t[0] for t in cur.fetchall()]
            conn.close()

            expected = {
                'fee_items','fee_structures','structure_lines',
                'student_fees','payments'
            }

            if expected.issubset(set(tables)):
                messagebox.showinfo(
                    "Success",
                    "All fee tables initialized successfully!"
                )
            else:
                messagebox.showwarning(
                    "Warning",
                    f"Missing tables: {expected - set(tables)}"
                )
        except Exception as e:
            messagebox.showerror("Error", f"DB Init Failed:\n{e}")
