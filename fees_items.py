# fees_items.py → READY TO USE
# Features:
# - Add / Edit / Delete fee_items
# - Auto-create fee_items table if missing
# - Standalone run support

import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from customtkinter import CTkScrollableFrame

DB = "students.db"


def ensure_fee_items_table():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS fee_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL CHECK(amount > 0),
            created_at TEXT DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()


ensure_fee_items_table()


class FeeItems(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.editing_id = None  # Track if editing
        self.build_ui()

    def build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)

        ctk.CTkButton(
            header,
            text="Back",
            font=("Arial", 14),
            command=self.back_callback if self.back_callback else lambda: None,
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="FEE ITEMS MASTER",
            font=("Montserrat", 28, "bold"),
            text_color="#00e4ff",
        ).pack(side="left", padx=20)

        # Form
        form = ctk.CTkFrame(self, fg_color="#121217", corner_radius=15)
        form.pack(padx=30, pady=20, fill="x")

        # Input fields
        self.code = ctk.CTkEntry(
            form, placeholder_text="Code (e.g. TUI01)", width=200
        )
        self.title = ctk.CTkEntry(
            form, placeholder_text="Title (e.g. Tuition Fee)", width=300
        )
        self.amount = ctk.CTkEntry(
            form, placeholder_text="Amount (e.g. 5000)", width=150
        )
        self.desc = ctk.CTkEntry(
            form, placeholder_text="Description (optional)", width=400
        )

        self.code.grid(row=0, column=0, padx=15, pady=15)
        self.title.grid(row=0, column=1, padx=15, pady=15)
        self.amount.grid(row=0, column=2, padx=15, pady=15)
        self.desc.grid(
            row=1, column=0, columnspan=3, padx=15, pady=10, sticky="ew"
        )

        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=3, pady=20)

        self.save_btn = ctk.CTkButton(
            btn_frame,
            text="SAVE ITEM",
            width=200,
            height=50,
            fg_color="#27c557",
            font=("Arial", 16, "bold"),
            command=self.save_item,
        )
        self.save_btn.pack(side="left", padx=20)

        ctk.CTkButton(
            btn_frame,
            text="CLEAR",
            width=150,
            height=50,
            fg_color="#666",
            command=self.clear_form,
        ).pack(side="left", padx=10)

        # Scrollable list of items
        self.items_scroll = CTkScrollableFrame(
            self, fg_color="#121217", corner_radius=15
        )
        self.items_scroll.pack(padx=30, pady=20, fill="both", expand=True)

        self.load_items()

    def back(self):
        if self.back_callback:
            self.back_callback()

    def save_item(self):
        code = self.code.get().strip().upper()
        title = self.title.get().strip()
        amount_str = self.amount.get().strip()
        desc = self.desc.get().strip()

        if not code or not title or not amount_str:
            messagebox.showwarning(
                "Required", "Code, Title and Amount are required!"
            )
            return

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except ValueError:
            messagebox.showerror(
                "Invalid", "Amount must be a positive number!"
            )
            return

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        try:
            if self.editing_id:
                # Update existing (rowcount SQLite me unreliable hai, direct commit karte hain)
                c.execute(
                    """
                    UPDATE fee_items
                    SET code=?, title=?, amount=?, description=?
                    WHERE id=?
                    """,
                    (code, title, amount, desc, self.editing_id),
                )
                conn.commit()
                messagebox.showinfo(
                    "Success", f"Fee item '{title}' updated!"
                )
                self.clear_form(is_edit=False)
                self.load_items()
            else:
                # Insert new, check uniqueness
                c.execute("SELECT id FROM fee_items WHERE code=?", (code,))
                if c.fetchone():
                    messagebox.showerror(
                        "Error", "Code already exists! Use unique code."
                    )
                else:
                    c.execute(
                        "INSERT INTO fee_items (code, title, amount, description) "
                        "VALUES (?, ?, ?, ?)",
                        (code, title, amount, desc),
                    )
                    conn.commit()
                    messagebox.showinfo(
                        "Success", f"Fee item '{title}' saved!"
                    )
                    self.clear_form(is_edit=False)
                    self.load_items()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            conn.close()

    def clear_form(self, is_edit=True):
        self.code.delete(0, "end")
        self.title.delete(0, "end")
        self.amount.delete(0, "end")
        self.desc.delete(0, "end")
        if is_edit:
            self.editing_id = None
            self.save_btn.configure(text="SAVE ITEM")

    def load_items(self):
        # Clear scrollable frame
        for widget in self.items_scroll.winfo_children():
            widget.destroy()

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute(
            "SELECT id, code, title, amount, description "
            "FROM fee_items ORDER BY code"
        )
        rows = c.fetchall()
        conn.close()

        if not rows:
            ctk.CTkLabel(
                self.items_scroll,
                text="No fee items yet. Create one!",
                font=("Arial", 16),
                text_color="#888",
            ).pack(pady=50)
        else:
            for item_id, code, title, amt, desc in rows:
                item_frame = ctk.CTkFrame(
                    self.items_scroll, fg_color="#1e1e2e", corner_radius=10
                )
                item_frame.pack(fill="x", pady=4, padx=10)

                info_frame = ctk.CTkFrame(
                    item_frame, fg_color="transparent"
                )
                info_frame.pack(
                    side="left", fill="x", expand=True, padx=15, pady=8
                )

                ctk.CTkLabel(
                    info_frame,
                    text=f"{code} → {title}",
                    font=("Arial", 16),
                    anchor="w",
                ).pack(anchor="w")

                if desc:
                    short = (
                        desc[:50] + "..." if len(desc) > 50 else desc
                    )
                    ctk.CTkLabel(
                        info_frame,
                        text=short,
                        font=("Arial", 12),
                        text_color="#aaa",
                        anchor="w",
                    ).pack(anchor="w")

                amt_label = ctk.CTkLabel(
                    item_frame,
                    text=f"₹{amt:.2f}",
                    font=("Arial", 16, "bold"),
                    text_color="#00ff88",
                )
                amt_label.pack(side="right", padx=15, pady=8)

                # Edit/Delete buttons
                btn_frame = ctk.CTkFrame(
                    item_frame, fg_color="transparent"
                )
                btn_frame.pack(side="right", padx=10)

                ctk.CTkButton(
                    btn_frame,
                    text="Edit",
                    width=60,
                    fg_color="#00b8ff",
                    command=lambda iid=item_id,
                    cd=code,
                    tl=title,
                    am=amt,
                    ds=desc: self.edit_item(
                        iid, cd, tl, am, ds
                    ),
                ).pack(side="left", padx=2)

                ctk.CTkButton(
                    btn_frame,
                    text="Delete",
                    width=60,
                    fg_color="#ff6b6b",
                    command=lambda iid=item_id: self.delete_item(
                        iid
                    ),
                ).pack(side="left", padx=2)

    def edit_item(self, item_id, code, title, amt, desc):
        self.editing_id = item_id
        self.code.delete(0, "end")
        self.code.insert(0, code)
        self.title.delete(0, "end")
        self.title.insert(0, title)
        self.amount.delete(0, "end")
        self.amount.insert(0, str(amt))
        self.desc.delete(0, "end")
        self.desc.insert(0, desc or "")
        self.save_btn.configure(text="UPDATE ITEM")

    def delete_item(self, item_id):
        if messagebox.askyesno(
            "Confirm", "Delete this fee item? This cannot be undone!"
        ):
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute("DELETE FROM fee_items WHERE id=?", (item_id,))
            conn.commit()
            conn.close()
            self.load_items()
            messagebox.showinfo("Deleted", "Item removed successfully!")


# Standalone run support
if __name__ == "__main__":
    import tkinter as tk

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = tk.Tk()
    root.title("Fee Items Master")
    root.geometry("900x600")

    frame = FeeItems(root, back_callback=root.destroy)
    frame.pack(fill="both", expand=True)

    root.mainloop()
