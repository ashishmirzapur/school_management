# =============================== 
#   EMPLOYEE HOME (UPDATED - ONLY 4 CARDS)
# ===============================

import customtkinter as ctk
import tkinter.messagebox as messagebox

# ===============================
# SAFE IMPORTS (NO SYNTAX ERROR)
# ===============================

try:
    from employee_hire import EmployeeHireForm
except ImportError:
    EmployeeHireForm = None

try:
    from EmployeeList import EmployeeList
except ImportError:
    try:
        from employee_list import EmployeeList
    except ImportError:
        EmployeeList = None

try:
    from employee_profile import EmployeeProfile
except ImportError:
    EmployeeProfile = None

try:
    from edit_employee import EditEmployeeForm
except ImportError:
    Edit_EmployeeForm = None
from salary_ui import SalaryUI

class EmployeeHome(ctk.CTkFrame):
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
            except:
                try:
                    widget.grid_forget()
                except:
                    pass

    # =============================== 
    # MAIN UI
    # =============================== 
    def build_ui(self):
        self.clear_content()

        # Header
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.pack(fill='x', padx=30, pady=20)

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="Back to Dashboard",
                font=("Arial", 16),
                fg_color="#333355",
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text='EMPLOYEE MANAGEMENT',
            font=('Montserrat', 36, 'bold'),
            text_color='#00d4ff'
        ).pack(side='left', padx=20)

        # Cards Grid
        grid = ctk.CTkFrame(self, fg_color='transparent')
        grid.pack(fill='both', expand=True, padx=40, pady=30)

        cards = [
            ("New Hire", self.open_hire,
             "Register new employee with photo & details", "#00d4ff"),

            ("Employee List", self.open_list,
             "View, search, edit, delete & export employees", "#00ff88"),

            ("Salary Management", self.open_salary,
             "Manage salary slips, payments & deductions", "#4CAF50"),

            ("Attendance", self.open_attendance,
             "Mark daily attendance & generate reports", "#2196F3"),
        ]

        for i, (title, cmd, desc, color) in enumerate(cards):
            if i % 2 == 0:
                row_frame = ctk.CTkFrame(grid, fg_color='transparent')
                row_frame.pack(pady=15, fill='x')

            card = ctk.CTkFrame(
                row_frame,
                width=500,
                height=200,
                corner_radius=20,
                fg_color="#1a1a2e",
                border_width=2,
                border_color=color
            )
            card.pack(side='left', padx=30, expand=True, fill='both')
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=('Montserrat', 28, 'bold'),
                text_color=color
            ).pack(pady=(25, 10))

            ctk.CTkLabel(
                card,
                text=desc,
                font=('Arial', 14),
                text_color='#cccccc',
                wraplength=420
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                card,
                text="OPEN",
                width=180,
                height=50,
                fg_color=color,
                hover_color=color,
                font=('Arial', 18, 'bold'),
                command=cmd
            ).pack(pady=(0, 25))

    # =============================== 
    # PAGE OPEN FUNCTIONS (LAZY IMPORTS)
    # =============================== 

    def open_hire(self):
        self.clear_content()
        if EmployeeHireForm:
            page = EmployeeHireForm(self, back_callback=self.build_ui)
            page.pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "Employee Hire Form missing!")

    def open_list(self):
        self.clear_content()
        if EmployeeList:
            EmployeeList(
                self,
                open_profile_callback=self.open_profile,
                open_edit_callback=self.open_edit,
                back_callback=self.build_ui
            ).pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "Employee List missing!")

    def open_salary(self):
        self.clear_content()
        try:
            from salary_ui import SalaryUI
            SalaryUI(self, back_callback=self.build_ui).pack(fill="both", expand=True)
        except Exception as e:
            messagebox.showerror("Error", f"Salary Module Error:\n{e}")


    def open_attendance(self):
        self.clear_content()
        try:
            from attendance_management import AttendancePage
            AttendancePage(self, back_callback=self.build_ui).pack(fill="both", expand=True)
        except:
            messagebox.showinfo("Coming Soon", "Attendance Page not added yet")

    # =============================== 
    # PROFILE / EDIT
    # =============================== 

    def open_profile(self, employee_id):
        if EmployeeProfile:
            self.clear_content()
            EmployeeProfile(
                self, employee_id, back_callback=self.open_list
            ).pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "Employee Profile missing!")

    def open_edit(self, employee_id):
        if EditEmployeeForm:
            self.clear_content()
            EditEmployeeForm(
                self, employee_id, back_callback=self.open_list
            ).pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "Edit Employee missing!")