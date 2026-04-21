# login.py – FINAL SAFE VERSION (ROOT FROM run.py)

import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import json, os, webbrowser

from database import init_db
from main import MainApp

# ================= CONFIG =================
DB_FILE = "students.db"
REMEMBER_FILE = "remember.json"
# =========================================


class LoginApp:
    def __init__(self, root):
        self.root = root
        init_db()

        # ---------- AUTO LOGIN ----------
        if os.path.exists(REMEMBER_FILE):
            try:
                with open(REMEMBER_FILE, "r") as f:
                    data = json.load(f)
                self.root.after(100, lambda: MainApp(self.root, data["role"], data["username"]))
                return
            except:
                pass
        # --------------------------------

        self.current_mode = "dark"

        # ---------- THEME TOGGLE ----------
        self.mode_btn = ctk.CTkButton(
            self.root,
            text="☀ Light Mode",
            width=130,
            height=35,
            command=self.toggle_mode
        )
        self.mode_btn.place(relx=0.98, rely=0.02, anchor="ne")
        # ----------------------------------

        # ---------- HEADER ----------
        # ---------- SCHOOL NAME ----------
        ctk.CTkLabel(
            self.root,
            text="R.V.S. PUBLIC SCHOOL",
            font=("Arial", 26, "bold"),
            text_color="#22c55e"
        ).pack(pady=(40, 5))

        ctk.CTkLabel(
            self.root,
            text="Azadnagar, Jalalabad, Shahjahanpur (U.P.)",
            font=("Arial", 14),
            text_color="#aaa"
        ).pack()
        ctk.CTkLabel(
            self.root,
            text="SCHOOL PRO",
            font=("Montserrat", 30, "bold"),
            text_color="#00d4ff"
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            self.root,
            text="Management System",
            font=("Arial", 16),
            text_color="#ccc"
        ).pack(pady=(0, 10))
        # ---------------------------

        # ---------- LOGIN CARD ----------
        frame = ctk.CTkFrame(self.root, corner_radius=20)
        frame.pack(pady=20, padx=50)

        ctk.CTkLabel(frame, text="Login", font=("Arial", 22, "bold")).pack(pady=20)

        self.user = ctk.CTkEntry(frame, placeholder_text="Username", width=320, height=45)
        self.user.pack(pady=10)

        self.pwd = ctk.CTkEntry(frame, placeholder_text="Password", show="*", width=320, height=45)
        self.pwd.pack(pady=10)

        self.remember_var = ctk.BooleanVar()
        ctk.CTkCheckBox(
            frame,
            text="Remember Me",
            variable=self.remember_var
        ).pack(pady=5)

        ctk.CTkButton(
            frame,
            text="LOGIN",
            width=320,
            height=45,
            fg_color="#00d4ff",
            command=self.login
        ).pack(pady=20)

        ctk.CTkLabel(
            frame,
            text="admin / admin123",
            text_color="#888"
        ).pack(pady=5)
        # --------------------------------

        # ---------- FOOTER ----------
        footer = ctk.CTkFrame(self.root, fg_color="transparent")
        footer.pack(side="bottom", fill="x", pady=10)

        ctk.CTkLabel(
            footer,
            text="Powered by Ashirwad Infotech IT Services Pvt Ltd",
            font=("Arial", 13, "bold")
        ).pack()

        wa = ctk.CTkLabel(
            footer,
            text="📱 WhatsApp : 6386609244",
            font=("Arial", 12, "bold"),
            text_color="#25D366",
            cursor="hand2"
        )
        wa.pack(pady=2)
        wa.bind("<Button-1>", lambda e: self.open_whatsapp())

        mail = ctk.CTkLabel(
            footer,
            text="✉ Mail : ashirwadinfotechpvtltd@gmail.com",
            font=("Arial", 12, "bold"),
            text_color="#1e90ff",
            cursor="hand2"
        )
        mail.pack()
        mail.bind("<Button-1>", lambda e: self.open_email())
        # ----------------------------

    # ============ FUNCTIONS ============

    def toggle_mode(self):
        if self.current_mode == "dark":
            ctk.set_appearance_mode("light")
            self.current_mode = "light"
            self.mode_btn.configure(text="🌙 Dark Mode")
        else:
            ctk.set_appearance_mode("dark")
            self.current_mode = "dark"
            self.mode_btn.configure(text="☀ Light Mode")

    def open_whatsapp(self):
        webbrowser.open("https://wa.me/916386609244")

    def open_email(self):
        webbrowser.open(
            "https://mail.google.com/mail/?view=cm&fs=1&to=ashirwadinfotechpvtltd@gmail.com"
        )

    def login(self):
        u = self.user.get().strip()
        p = self.pwd.get().strip()

        if not u or not p:
            messagebox.showerror("Error", "Username & Password required")
            return

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute(
            "SELECT role FROM users WHERE username=? AND password=?",
            (u, p)
        )
        res = c.fetchone()
        conn.close()

        if res:
            if self.remember_var.get():
                with open(REMEMBER_FILE, "w") as f:
                    json.dump({"username": u, "role": res[0]}, f)

            for w in self.root.winfo_children():
                w.destroy()

            MainApp(self.root, res[0], u)
        else:
            messagebox.showerror("Error", "Invalid credentials!")
