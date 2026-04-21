# change_password.py

import customtkinter as ctk
from tkinter import messagebox
import sqlite3

DB_FILE = "students.db"


class ChangePasswordPage(ctk.CTkFrame):
    """
    Logged-in user apna password yahan se change karega.
    """

    def __init__(self, parent, username, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.username = username
        self.back_callback = back_callback

        ctk.CTkLabel(
            self,
            text="CHANGE PASSWORD",
            font=("Arial", 24, "bold"),
            text_color="#00e4ff",
        ).pack(pady=25)

        box = ctk.CTkFrame(self, fg_color="#1b1e2b", corner_radius=12)
        box.pack(padx=40, pady=20, fill="x")

        # Current password
        ctk.CTkLabel(box, text="Current Password").grid(
            row=0, column=0, padx=15, pady=(20, 6), sticky="w"
        )
        self.cur_pwd = ctk.CTkEntry(box, show="*", width=260)
        self.cur_pwd.grid(row=0, column=1, padx=15, pady=(20, 6))

        # New password
        ctk.CTkLabel(box, text="New Password").grid(
            row=1, column=0, padx=15, pady=6, sticky="w"
        )
        self.new_pwd1 = ctk.CTkEntry(box, show="*", width=260)
        self.new_pwd1.grid(row=1, column=1, padx=15, pady=6)

        # Confirm password
        ctk.CTkLabel(box, text="Confirm New Password").grid(
            row=2, column=0, padx=15, pady=6, sticky="w"
        )
        self.new_pwd2 = ctk.CTkEntry(box, show="*", width=260)
        self.new_pwd2.grid(row=2, column=1, padx=15, pady=6)

        # Buttons
        btn_row = ctk.CTkFrame(box, fg_color="transparent")
        btn_row.grid(row=3, column=0, columnspan=2, pady=18)

        ctk.CTkButton(
            btn_row,
            text="Update Password",
            fg_color="#27c557",
            width=180,
            command=self.update_password,
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_row,
            text="Back",
            fg_color="#555",
            width=120,
            command=self.go_back,
        ).pack(side="left", padx=10)

    def go_back(self):
        if self.back_callback:
            self.back_callback()

    def update_password(self):
        cur = self.cur_pwd.get()
        p1 = self.new_pwd1.get()
        p2 = self.new_pwd2.get()

        if not cur or not p1 or not p2:
            messagebox.showwarning("Required", "All fields are required.")
            return
        if p1 != p2:
            messagebox.showerror("Error", "New passwords do not match.")
            return
        if len(p1) < 6:
            messagebox.showwarning(
                "Weak password", "Password length must be at least 6 characters."
            )
            return

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "SELECT password FROM users WHERE username=?",
            (self.username,),
        )
        row = c.fetchone()
        if not row or row[0] != cur:
            conn.close()
            messagebox.showerror("Error", "Current password is incorrect.")
            return

        c.execute(
            "UPDATE users SET password=?, must_change=0 WHERE username=?",
            (p1, self.username),
        )
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Password updated successfully.")
        self.cur_pwd.delete(0, "end")
        self.new_pwd1.delete(0, "end")
        self.new_pwd2.delete(0, "end")
