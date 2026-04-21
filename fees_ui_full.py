# fees_ui_full.py
# FULL FEES ASSIGN UI — Fully compatible with fees_full_system.py and fees_home.py

import customtkinter as ctk
from tkinter import messagebox
import sqlite3
from fees_full_system import DB, assign_fee, get_last_bill


class FeesUI(ctk.CTkFrame):
    def __init__(self, parent, back=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back
        self.selected_student = None
        self.build_ui()

    # -------------------------- UI BUILD --------------------------
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)

        ctk.CTkButton(header, text="← Back", fg_color="#333", command=self.go_back).pack(side="left")
        ctk.CTkLabel(header, text="Assign Fees", font=("Arial", 26, "bold"), text_color="#00e4ff").pack(side="left", padx=20)

        # Search Student Box
        search_frame = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=10)

        self.search_entry = ctk.CTkEntry(search_frame, width=280, placeholder_text="Admission No / Name / Phone")
        self.search_entry.grid(row=0, column=0, padx=10, pady=10)

        ctk.CTkButton(search_frame, text="Search", fg_color="#00b8ff", command=self.search_student).grid(row=0, column=1, padx=10)

        # Student Info Section
        self.info_frame = ctk.CTkFrame(self, fg_color="#0a0a14", corner_radius=10)
        self.info_frame.pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(self.info_frame, text="Search student first", text_color="#777").pack(pady=15)

        # Fee Structure / Due date Section
        fee_frame = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        fee_frame.pack(fill="x", padx=20, pady=10)

        # Structures dropdown
        ctk.CTkLabel(fee_frame, text="Select Fee Structure", font=("Arial", 16)).grid(row=0, column=0, padx=10, pady=10)
        self.struct_box = ctk.CTkComboBox(fee_frame, width=260, values=self.load_structures())
        self.struct_box.set("Select Structure")
        self.struct_box.grid(row=0, column=1, padx=10)

        # Due Date
        ctk.CTkLabel(fee_frame, text="Due Date (YYYY-MM-DD)", font=("Arial", 16)).grid(row=1, column=0, padx=10, pady=10)
        self.due_entry = ctk.CTkEntry(fee_frame, width=200, placeholder_text="2025-01-05")
        self.due_entry.grid(row=1, column=1, padx=10)

        # Assign Button
        ctk.CTkButton(fee_frame, text="Assign Fees", fg_color="#28c76f", height=45,
                      font=("Arial", 18, "bold"), command=self.assign_fees).grid(row=2, column=0, columnspan=2, pady=20)

    # -------------------------- BACK --------------------------
    def go_back(self):
        if self.back_callback:
            self.back_callback()

    # -------------------------- LOAD STRUCTURES --------------------------
    def load_structures(self):
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT id, name FROM fee_structures")
        rows = c.fetchall()
        conn.close()
        return [f"{r[0]} - {r[1]}" for r in rows] if rows else ["No data"]

    # -------------------------- STUDENT SEARCH --------------------------
    def search_student(self):
        value = self.search_entry.get().strip()
        if not value:
            messagebox.showwarning("Input Required", "Enter something to search.")
            return

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("SELECT id, admission_no, name, class, section, phone FROM students WHERE admission_no=? OR phone=? OR name LIKE ?",
                  (value, value, f"%{value}%"))
        student = c.fetchone()
        conn.close()

        for w in self.info_frame.winfo_children():
            w.destroy()

        if not student:
            ctk.CTkLabel(self.info_frame, text="No student found", text_color="red").pack(pady=15)
            return

        self.selected_student = student
        sid, adm, nm, cl, sec, ph = student

        box = ctk.CTkFrame(self.info_frame, fg_color="#151521", corner_radius=10)
        box.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(box, text=f"Name: {nm}", font=("Arial", 18, "bold"), text_color="#00e4ff").pack(anchor="w", padx=10)
        ctk.CTkLabel(box, text=f"Admission No: {adm}", font=("Arial", 15)).pack(anchor="w", padx=10)
        ctk.CTkLabel(box, text=f"Class: {cl}-{sec}", font=("Arial", 15)).pack(anchor="w", padx=10)
        ctk.CTkLabel(box, text=f"Phone: {ph}", font=("Arial", 15)).pack(anchor="w", padx=10, pady=4)

        last = get_last_bill(sid)
        if last:
            name, base, disc, fine, total, due, nxt = last
            ctk.CTkLabel(box, text=f"Last Bill → {name} | Total: ₹{total} | Due: {due}", text_color="#ffd93d",
                         font=("Arial", 14)).pack(anchor="w", padx=10, pady=5)

    # -------------------------- ASSIGN FEES --------------------------
    def assign_fees(self):
        if not self.selected_student:
            messagebox.showwarning("Missing", "Select a student first")
            return

        struct_val = self.struct_box.get()
        if "-" not in struct_val:
            messagebox.showwarning("Invalid", "Select a valid fee structure")
            return

        struct_id = int(struct_val.split(" - ")[0])
        due_date = self.due_entry.get().strip()

        try:
            result = assign_fee(self.selected_student[0], struct_id, due_date)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        messagebox.showinfo(
            "Success",
            f"Fees Assigned Successfully!\n\nTotal Payable: ₹{result['total']}\nNext Due Date: {result['next_due']}"
        )


# -------------------------- DEMO RUN --------------------------
if __name__ == "__main__":
    import tkinter as tk
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    root = tk.Tk()
    root.geometry("900x700")
    root.title("Fees UI Demo")

    app = FeesUI(root)
    app.pack(fill="both", expand=True)

    root.mainloop()
