import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from datetime import datetime

DB_FILE = "students.db"


class CashBankTransferPage(ctk.CTkFrame):
    """
    Simple contra entry screen:
    - Cash → Bank  : cash_out (cash_book), credit (bank_book)
    - Bank → Cash  : cash_in  (cash_book), debit  (bank_book)
    """

    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.build_ui()

    def build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#121225")
        header.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(
            header, text="Back", width=80,
            fg_color="#333355",
            command=self._go_back
        ).pack(side="left", padx=(5, 10))

        ctk.CTkLabel(
            header,
            text="Cash / Bank Transfer (Contra Entry)",
            font=("Montserrat", 20, "bold"),
            text_color="#00e4ff",
        ).pack(side="left", padx=5, pady=8)

        # Form
        form = ctk.CTkFrame(self, fg_color="#121225")
        form.pack(fill="x", padx=10, pady=(0, 10))

        # Date
        ctk.CTkLabel(form, text="Date").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.date_entry = ctk.CTkEntry(form, width=140)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=1, padx=5, pady=10, sticky="w")

        # Transfer Type
        ctk.CTkLabel(form, text="Transfer Type").grid(row=0, column=2, padx=10, pady=10, sticky="w")
        self.type_combo = ctk.CTkComboBox(
            form,
            values=["Cash → Bank", "Bank → Cash"],
            width=160,
        )
        self.type_combo.set("Cash → Bank")
        self.type_combo.grid(row=0, column=3, padx=5, pady=10, sticky="w")

        # Amount
        ctk.CTkLabel(form, text="Amount").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.amount_entry = ctk.CTkEntry(form, width=140)
        self.amount_entry.grid(row=1, column=1, padx=5, pady=10, sticky="w")

        # Remarks
        ctk.CTkLabel(form, text="Remarks / Description").grid(row=1, column=2, padx=10, pady=10, sticky="w")
        self.remark_entry = ctk.CTkEntry(form, width=260)
        self.remark_entry.grid(row=1, column=3, padx=5, pady=10, sticky="w")

        # Save button
        ctk.CTkButton(
            form,
            text="Save Transfer",
            width=180,
            fg_color="#27c557",
            command=self.save_transfer,
        ).grid(row=2, column=0, columnspan=4, pady=(5, 12))

    def _go_back(self):
        if self.back_callback:
            self.back_callback()

    # =============== SAVE CONTRA ===============
    def save_transfer(self):
        try:
            trn_date = self.date_entry.get().strip()
            trn_type = self.type_combo.get()
            remarks = self.remark_entry.get().strip() or trn_type

            if not trn_date:
                messagebox.showwarning("Required", "Date is required.")
                return

            try:
                amt = float(self.amount_entry.get())
            except Exception:
                messagebox.showwarning("Required", "Valid amount is required.")
                return

            if amt <= 0:
                messagebox.showwarning("Required", "Amount must be greater than zero.")
                return

            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()

            # Common description
            desc = f"Contra: {trn_type} ({remarks})"

            if trn_type == "Cash → Bank":
                # Cash book: cash goes out
                c.execute(
                    """
                    INSERT INTO cash_book
                    (entry_date, description, cash_in, cash_out, ref_type, ref_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        trn_date,
                        desc,
                        0.0,        # cash_in
                        amt,        # cash_out
                        "CONTRA",
                        None,
                    ),
                )

                # Bank book: money credited to bank
                c.execute(
                    """
                    INSERT INTO bank_book
                    (entry_date, description, credit, debit, ref_type, ref_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        trn_date,
                        desc,
                        amt,        # credit
                        0.0,        # debit
                        "CONTRA",
                        None,
                    ),
                )

            else:  # "Bank → Cash"
                # Bank book: money debited from bank
                c.execute(
                    """
                    INSERT INTO bank_book
                    (entry_date, description, credit, debit, ref_type, ref_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        trn_date,
                        desc,
                        0.0,        # credit
                        amt,        # debit
                        "CONTRA",
                        None,
                    ),
                )

                # Cash book: cash comes in
                c.execute(
                    """
                    INSERT INTO cash_book
                    (entry_date, description, cash_in, cash_out, ref_type, ref_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        trn_date,
                        desc,
                        amt,        # cash_in
                        0.0,        # cash_out
                        "CONTRA",
                        None,
                    ),
                )

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Contra transfer saved successfully.")
            # Clear amount/remarks for next entry
            self.amount_entry.delete(0, "end")
            self.remark_entry.delete(0, "end")

        except Exception as e:
            try:
                conn.rollback()
                conn.close()
            except Exception:
                pass
            messagebox.showerror("Error", str(e))


# Standalone testing
if __name__ == "__main__":
    import tkinter as tk
    ctk.set_appearance_mode("dark")
    root = tk.Tk()
    root.geometry("700x300")
    root.title("Cash / Bank Transfer")
    page = CashBankTransferPage(root)
    page.pack(fill="both", expand=True)
    root.mainloop()
