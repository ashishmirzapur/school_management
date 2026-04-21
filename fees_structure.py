# fees_structure.py → READY TO USE (Scrollable Existing Structures)

import customtkinter as ctk
import sqlite3
from tkinter import messagebox

DB = "students.db"


class FeeStructures(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.temp_list = []  # (code, frequency)
        self.build()

    # ================= UI BUILD =================
    def build(self):
        # ---------- HEADER ----------
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=12)

        ctk.CTkButton(header, text="Back", command=self.back, width=80).pack(side="left")

        ctk.CTkLabel(
            header,
            text="FEE STRUCTURES",
            font=("Montserrat", 26, "bold"),
            text_color="#00e4ff",
        ).pack(side="left", padx=10)

        # ---------- CREATE NEW ----------
        ctk.CTkLabel(
            self,
            text="CREATE NEW STRUCTURE",
            font=("Arial", 18, "bold"),
            text_color="#ffd93d",
        ).pack(anchor="w", padx=20, pady=(15, 10))

        form = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        form.pack(padx=20, pady=5, fill="x")

        self.name = ctk.CTkEntry(
            form, placeholder_text="Structure Name (eg. Monthly Plan)"
        )
        self.desc = ctk.CTkEntry(
            form, placeholder_text="Short Description"
        )

        self.items_box = ctk.CTkComboBox(
            form, values=self.get_item_codes(), width=250
        )
        self.items_box.set("Select Item")

        self.freq_box = ctk.CTkComboBox(
            form,
            values=["monthly", "quarterly", "halfyearly", "yearly", "one-time"],
            width=150,
        )
        self.freq_box.set("monthly")

        self.name.grid(row=0, column=0, padx=10, pady=10)
        self.desc.grid(row=0, column=1, padx=10, pady=10)
        self.items_box.grid(row=1, column=0, padx=10, pady=10)
        self.freq_box.grid(row=1, column=1, padx=10, pady=10)

        ctk.CTkButton(
            form, text="Add Item", width=120, command=self.add_item_to_temp
        ).grid(row=1, column=2, padx=10)

        # ---------- TEMP ITEMS ----------
        self.temp_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.temp_frame.pack(fill="x", padx=20, pady=10)
        self.render_temp()

        ctk.CTkButton(
            self,
            text="Create Structure",
            fg_color="#22c55e",
            command=self.create_structure,
        ).pack(pady=10)

        # ---------- EXISTING ----------
        ctk.CTkLabel(
            self,
            text="EXISTING STRUCTURES",
            font=("Arial", 18, "bold"),
            text_color="#ffd93d",
        ).pack(anchor="w", padx=20, pady=(20, 10))

        search = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        search.pack(padx=20, pady=5, fill="x")

        ctk.CTkLabel(search, text="Search:").pack(side="left", padx=10)

        self.search_entry = ctk.CTkEntry(
            search, width=300, placeholder_text="Search by structure name..."
        )
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.display_structures())

        ctk.CTkButton(
            search, text="Refresh", width=100, command=self.refresh_structures
        ).pack(side="left", padx=5)

        # ---------- SCROLLABLE LIST ----------
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#00b8ff",
            scrollbar_button_hover_color="#0090cc",
        )
        self.list_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.refresh_structures()

    # ================= HELPERS =================
    def back(self):
        if self.back_callback:
            self.back_callback()

    def get_item_codes(self):
        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute("SELECT code FROM fee_items ORDER BY code")
            data = [r[0] for r in c.fetchall()]
            conn.close()
            return data or ["No items found"]
        except:
            return ["Error loading items"]

    # ================= TEMP ITEMS =================
    def add_item_to_temp(self):
        code = self.items_box.get()
        freq = self.freq_box.get()

        if code in ["Select Item", "No items found"] or not code:
            return

        if (code, freq) not in self.temp_list:
            self.temp_list.append((code, freq))
            self.render_temp()

    def render_temp(self):
        for w in self.temp_frame.winfo_children():
            w.destroy()

        if not self.temp_list:
            ctk.CTkLabel(
                self.temp_frame,
                text="No items added yet.",
                text_color="#888888",
            ).pack()
            return

        for code, freq in self.temp_list:
            box = ctk.CTkFrame(self.temp_frame, fg_color="#1e1e2e", corner_radius=8)
            box.pack(side="left", padx=6)

            ctk.CTkLabel(box, text=f"{code} ({freq})").pack(side="left", padx=10)

            ctk.CTkButton(
                box,
                text="×",
                width=22,
                fg_color="#ff6b6b",
                command=lambda x=(code, freq): self.remove_item(x),
            ).pack(side="right", padx=5)

    def remove_item(self, item):
        self.temp_list.remove(item)
        self.render_temp()

    # ================= DB LOGIC =================
    def create_structure(self):
        name = self.name.get().strip()
        desc = self.desc.get().strip()

        if not name or not self.temp_list:
            messagebox.showwarning("Required", "Name and items required!")
            return

        conn = sqlite3.connect(DB)
        c = conn.cursor()

        c.execute("SELECT id FROM fee_structures WHERE name=?", (name,))
        if c.fetchone():
            messagebox.showwarning("Duplicate", "Structure already exists!")
            conn.close()
            return

        c.execute(
            "INSERT INTO fee_structures (name, description) VALUES (?,?)",
            (name, desc),
        )
        struct_id = c.lastrowid

        for code, freq in self.temp_list:
            c.execute("SELECT id FROM fee_items WHERE code=?", (code,))
            row = c.fetchone()
            if row:
                c.execute(
                    """
                    INSERT INTO structure_lines
                    (structure_id, fee_item_id, frequency)
                    VALUES (?,?,?)
                    """,
                    (struct_id, row[0], freq),
                )

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Structure created successfully!")
        self.name.delete(0, "end")
        self.desc.delete(0, "end")
        self.temp_list.clear()
        self.render_temp()
        self.refresh_structures()

    # ================= LISTING =================
    def refresh_structures(self):
        self.search_entry.delete(0, "end")
        self.display_structures()

    def display_structures(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        q = self.search_entry.get().strip()
        conn = sqlite3.connect(DB)
        c = conn.cursor()

        if q:
            c.execute(
                "SELECT id,name,description FROM fee_structures WHERE name LIKE ? ORDER BY name",
                (f"%{q}%",),
            )
        else:
            c.execute(
                "SELECT id,name,description FROM fee_structures ORDER BY name"
            )

        rows = c.fetchall()
        conn.close()

        if not rows:
            ctk.CTkLabel(
                self.list_frame,
                text="No structures found.",
                text_color="#888888",
            ).pack(pady=20)
            return

        for sid, name, desc in rows:
            self.render_row(sid, name, desc)

    def render_row(self, sid, name, desc):
        row = ctk.CTkFrame(self.list_frame, fg_color="#1e1e2e", corner_radius=10)
        row.pack(fill="x", padx=5, pady=5)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=15, pady=10)

        ctk.CTkLabel(info, text=name, font=("Arial", 15, "bold"), text_color="#00ff88").pack(anchor="w")
        if desc:
            ctk.CTkLabel(info, text=desc, text_color="#aaaaaa").pack(anchor="w")

        btn = ctk.CTkFrame(row, fg_color="transparent")
        btn.pack(side="right", padx=10)

        ctk.CTkButton(
            btn,
            text="View Items",
            width=100,
            fg_color="#00b8ff",
            command=lambda: self.view_items(sid, name),
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn,
            text="Delete",
            width=80,
            fg_color="#ff6b6b",
            command=lambda: self.delete_structure(sid, name),
        ).pack(side="left", padx=5)

    def view_items(self, sid, name):
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute(
            """
            SELECT fi.code, fi.title, fi.amount, sl.frequency
            FROM structure_lines sl
            JOIN fee_items fi ON sl.fee_item_id = fi.id
            WHERE sl.structure_id=?
            """,
            (sid,),
        )
        rows = c.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo("Empty", "No items found")
            return

        msg = f"Items in {name}:\n\n"
        total = 0
        for code, title, amt, freq in rows:
            msg += f"• {code} - {title} ({freq}) → ₹{amt}\n"
            total += amt
        msg += f"\nTotal: ₹{total}"

        messagebox.showinfo("Structure Items", msg)

    def delete_structure(self, sid, name):
        if not messagebox.askyesno("Confirm", f"Delete '{name}'?"):
            return

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("DELETE FROM fee_structures WHERE id=?", (sid,))
        conn.commit()
        conn.close()

        self.refresh_structures()


# ================= STANDALONE =================
if __name__ == "__main__":
    import tkinter as tk

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = tk.Tk()
    root.geometry("1000x700")
    root.title("Fee Structures")

    FeeStructures(root, back_callback=root.destroy).pack(fill="both", expand=True)
    root.mainloop()
