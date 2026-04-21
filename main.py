# main.py
# FINAL READY TO USE
# Professional Sidebar + Active Menu Highlight
# ROOT CONTROLLED BY run.py

import customtkinter as ctk
from tkinter import messagebox

from dashboard import Dashboard
from student_home import StudentHome
from employee_home import EmployeeHome
from fees_home import FeesHome
from account_home import AccountHome
from change_password import ChangePasswordPage
from timetable_home import TimeTableHome
from exam_home import ExamHome


class MainApp:
    def __init__(self, root, role="Admin", user="admin"):
        self.root = root
        self.role = role
        self.user = user
        self.user_menu_open = False
        self.menu_buttons = {}

        # ================= CLEAR ROOT =================
        for w in self.root.winfo_children():
            w.destroy()

        self.root.title("School Pro - School Management System")

        # ================= SIDEBAR =================
        self.sidebar = ctk.CTkFrame(
            self.root,
            width=260,
            fg_color="#020617",
            corner_radius=0,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # ---------- BRAND ----------
        ctk.CTkLabel(
            self.sidebar,
            text="School Pro",
            font=("Montserrat", 30, "bold"),
            text_color="#22d3ee",
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="School Management System",
            font=("Arial", 12),
            text_color="#94a3b8",
        ).pack(pady=(0, 25))

        ctk.CTkLabel(
            self.sidebar,
            text=f"Welcome\n{self.user.title()}",
            font=("Arial", 15),
            text_color="#22c55e",
        ).pack(pady=(0, 25))

        # ================= MENU =================
        menu = [
            ("Dashboard", self.show_dashboard),
            ("Student Management", self.show_student_home),
            ("Employee Management", self.show_employee_home),
            ("Fee Management", self.show_fees),
            ("Time Table Management", self.show_timetable),
            ("Exam & Result Management", self.show_exam_home),
            ("Account", self.show_account),
        ]

        for text, cmd in menu:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                height=52,
                font=("Arial", 16, "bold"),
                fg_color="transparent",
                hover_color="#1e293b",
                text_color="#e5e7eb",
                anchor="w",
                command=lambda c=cmd, t=text: self.switch_page(c, t),
            )
            btn.pack(pady=4, padx=18, fill="x")
            self.menu_buttons[text] = btn

        # ================= USER BUTTON =================
        self.user_btn = ctk.CTkButton(
            self.sidebar,
            text=f"{self.user.title()}  ▼",
            height=46,
            font=("Arial", 15, "bold"),
            fg_color="#020617",
            hover_color="#1e293b",
            border_width=1,
            border_color="#1e293b",
            text_color="#e5e7eb",
            anchor="w",
            command=self.toggle_user_menu,
        )
        self.user_btn.pack(side="bottom", pady=20, padx=18, fill="x")

        # ================= CONTENT =================
        self.content = ctk.CTkFrame(self.root, fg_color="#020617")
        self.content.pack(side="left", fill="both", expand=True, padx=18, pady=18)

        # Default page
        self.switch_page(self.show_dashboard, "Dashboard")

    # ================= MENU SWITCH =================
    def switch_page(self, command, active_text):
        for btn in self.menu_buttons.values():
            btn.configure(fg_color="transparent")

        self.menu_buttons[active_text].configure(fg_color="#1e293b")
        self.clear_content()
        command()

    # ================= USER MENU =================
    def toggle_user_menu(self):
        self.open_user_menu() if not self.user_menu_open else self.close_user_menu()

    def open_user_menu(self):
        self.user_menu_open = True
        self.user_btn.configure(text=f"{self.user.title()}  ▲")

        win = ctk.CTkToplevel(self.root)
        self._user_menu = win
        win.overrideredirect(True)
        win.attributes("-topmost", True)

        self.root.update_idletasks()
        x = self.root.winfo_rootx() + 20
        y = self.root.winfo_rooty() + self.root.winfo_height() - 220
        win.geometry(f"230x145+{x}+{y}")

        frame = ctk.CTkFrame(win, corner_radius=20)
        frame.pack(fill="both", expand=True)

        ctk.CTkLabel(
            frame,
            text=self.user.title(),
            font=("Arial", 14, "bold"),
        ).pack(anchor="w", padx=18, pady=(14, 6))

        ctk.CTkButton(
            frame,
            text="🔐  Change Password",
            fg_color="transparent",
            hover_color="#1e293b",
            anchor="w",
            command=lambda: (self.close_user_menu(), self.show_change_password()),
        ).pack(fill="x", padx=16, pady=5)

        ctk.CTkButton(
            frame,
            text="🚪  Logout",
            fg_color="transparent",
            hover_color="#4a2222",
            text_color="#ff8b8b",
            anchor="w",
            command=lambda: (self.close_user_menu(), self.logout()),
        ).pack(fill="x", padx=16, pady=(5, 12))

        win.bind("<FocusOut>", lambda e: self.close_user_menu())
        win.focus_force()

    def close_user_menu(self):
        if hasattr(self, "_user_menu") and self._user_menu.winfo_exists():
            self._user_menu.destroy()
        self.user_menu_open = False
        self.user_btn.configure(text=f"{self.user.title()}  ▼")

    # ================= COMMON =================
    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ================= PAGES =================
    def show_dashboard(self):
        Dashboard(self.content, self.role, self.user).pack(fill="both", expand=True)

    def show_student_home(self):
        StudentHome(self.content).pack(fill="both", expand=True)

    def show_employee_home(self):
        EmployeeHome(self.content).pack(fill="both", expand=True)

    def show_fees(self):
        FeesHome(self.content).pack(fill="both", expand=True)

    def show_timetable(self):
        TimeTableHome(self.content).pack(fill="both", expand=True)

    def show_exam_home(self):
        ExamHome(self.content).pack(fill="both", expand=True)

    def show_account(self):
        AccountHome(self.content).pack(fill="both", expand=True)

    def show_change_password(self):
        ChangePasswordPage(
            self.content,
            username=self.user,
        ).pack(fill="both", expand=True)

    # ================= LOGOUT =================
    def logout(self):
        if not messagebox.askyesno("Logout", "Do you really want to logout?"):
            return

        from login import LoginApp
        for w in self.root.winfo_children():
            w.destroy()

        LoginApp(self.root)
