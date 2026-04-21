# employee_hire.py – New Employee Hire Form (AdmissionForm Style) - FINAL

import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkcalendar import DateEntry
from PIL import Image
from datetime import datetime

from database import save_photo          # photos/EMPxxxx.jpg
from database import get_connection      # common DB connection (students.db)

THEME_COLOR = "#00d4ff"
BG_DARK = "#0f0f1f"
CARD_BG = "#1a1a2e"
LABEL_COLOR = "#cccccc"
REQUIRED_COLOR = "#ff6b6b"
BTN_GREEN = "#33cc33"
BTN_GREEN_H = "#28a428"


class EmployeeHireForm(ctk.CTkScrollableFrame):  # ★ SCROLLABLE FRAME ★
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color=BG_DARK)
        self.back_callback = back_callback
        self.photo_image = None
        self.current_photo_path = ""
        self.build_ui()

    def build_ui(self):
        # -------- Header --------
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=20)

        if self.back_callback:
            ctk.CTkButton(
                header, text="← Back", width=120,
                fg_color="#333355", hover_color="#222244",
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="EMPLOYEE HIRE FORM",
            font=("Montserrat", 36, "bold"),
            text_color=THEME_COLOR
        ).pack(pady=5)

        # -------- Main container --------
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=10)

        # LEFT: PHOTO PANEL
        left = ctk.CTkFrame(container, fg_color=CARD_BG, corner_radius=12)
        left.pack(side="left", padx=(0, 20), pady=10)

        ctk.CTkLabel(
            left, text="Employee Photo", text_color=THEME_COLOR,
            font=("Arial", 20, "bold")
        ).pack(pady=(15, 5))

        self.photo_label = ctk.CTkLabel(
            left, text="Click to Upload\nEmployee Photo",
            fg_color="#111827", text_color="#888888",
            width=320, height=420, corner_radius=12,
            font=("Arial", 16, "bold")
        )
        self.photo_label.pack(padx=10, pady=10)
        self.photo_label.bind("<Button-1>", lambda e: self.browse_photo())

        ctk.CTkButton(
            left, text="Select Photo",
            height=50, fg_color=THEME_COLOR,
            hover_color="#00b6db", command=self.browse_photo
        ).pack(pady=(0, 20))

        # RIGHT: FORM PANEL
        right = ctk.CTkFrame(container, fg_color=CARD_BG, corner_radius=12)
        right.pack(side="right", fill="both", expand=True, pady=10)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(padx=20, pady=20, fill="both", expand=True)

        # ===== Text Fields =====
        self.entries = {}
        self.combos = {}
        row = 0

        fields = [
            ("Full Name*", "Enter full name"),
            ("Email*", "Employee email"),
            ("Phone", "10-digit mobile"),
            ("Department", "Department name"),
        ]
        for label, ph in fields:
            required = label.endswith("*")
            clean = label.replace("*", "")
            ctk.CTkLabel(
                form, text=clean + (" *" if required else ""),
                font=("Arial", 16, "bold"),
                text_color=REQUIRED_COLOR if required else LABEL_COLOR
            ).grid(row=row, column=0, sticky="w", pady=8)

            entry = ctk.CTkEntry(form, width=380, height=40, placeholder_text=ph)
            entry.grid(row=row, column=1, padx=10, pady=8)
            self.entries[label] = entry
            row += 1

        # ===== Dropdowns =====
        dropdowns = {
            "Job Title*": ["Teacher", "Clerk", "Admin"],
        }
        for label, values in dropdowns.items():
            required = label.endswith("*")
            clean = label.replace("*", "")
            ctk.CTkLabel(
                form, text=clean + (" *" if required else ""),
                font=("Arial", 16, "bold"),
                text_color=REQUIRED_COLOR if required else LABEL_COLOR
            ).grid(row=row, column=0, sticky="w", pady=8)

            combo = ctk.CTkComboBox(form, width=380, values=values)
            combo.set(values[0])
            combo.grid(row=row, column=1, padx=10, pady=8)
            self.combos[label] = combo
            row += 1

        # Joining Date
        ctk.CTkLabel(
            form, text="Joining Date *",
            font=("Arial", 16, "bold"), text_color=REQUIRED_COLOR
        ).grid(row=row, column=0, sticky="w", pady=8)

        self.joining_date = DateEntry(form, width=20, date_pattern="yyyy-mm-dd")
        self.joining_date.set_date(datetime.now())
        self.joining_date.grid(row=row, column=1, padx=10, pady=8)
        row += 1

        # Salary
        ctk.CTkLabel(
            form, text="Salary *",
            font=("Arial", 16, "bold"), text_color=REQUIRED_COLOR
        ).grid(row=row, column=0, sticky="w", pady=8)

        self.salary_entry = ctk.CTkEntry(
            form, width=380, height=40,
            placeholder_text="Enter monthly salary (e.g., 50000)"
        )
        self.salary_entry.grid(row=row, column=1, padx=10, pady=8)
        row += 1

        # Submit button
        ctk.CTkButton(
            right, text="HIRE EMPLOYEE",
            height=60, fg_color=BTN_GREEN, hover_color=BTN_GREEN_H,
            font=("Montserrat", 22, "bold"),
            command=self.save_hire
        ).pack(pady=20)

    # ------------------ PHOTO UPLOAD ------------------
    def browse_photo(self):
        file = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")]
        )
        if not file:
            return

        try:
            img = Image.open(file).resize((320, 420), Image.Resampling.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(320, 420))
            self.photo_label.configure(image=ctk_img, text="")
            self.photo_image = ctk_img
            self.current_photo_path = file
        except Exception as e:
            messagebox.showerror("Photo Error", f"Invalid image file!\n{e}")

    # ------------------ SAVE ------------------
    def save_hire(self):
        missing = []
        if not self.entries["Full Name*"].get().strip():
            missing.append("Full Name")
        if not self.entries["Email*"].get().strip():
            missing.append("Email")
        if not self.current_photo_path:
            missing.append("Photo")
        if not self.salary_entry.get().strip():
            missing.append("Salary")

        if missing:
            messagebox.showerror("Required", "Please fill:\n" + "\n".join(missing))
            return

        email = self.entries["Email*"].get().strip()
        if "@" not in email or "." not in email:
            messagebox.showerror("Invalid Email", "Enter valid email!")
            return

        salary_str = self.salary_entry.get().strip()
        try:
            salary = float(salary_str)
            if salary <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Salary", "Salary must be a positive number!")
            return

        emp_id = "EMP" + datetime.now().strftime("%Y%m%d%H%M%S")
        photo_path = save_photo(self.current_photo_path, emp_id)

        try:
            conn = get_connection()
            c = conn.cursor()

            c.execute("""
                INSERT INTO employees (
                    employee_id, full_name, email, phone, job_title,
                    joining_date, salary, department, photo_path, status
                ) VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (
                emp_id,
                self.entries["Full Name*"].get().strip(),
                email,
                self.entries["Phone"].get().strip() or "-",
                self.combos["Job Title*"].get(),
                str(self.joining_date.get_date()),
                salary,
                self.entries["Department"].get().strip() or "Teaching",
                photo_path,
                "Active",
            ))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", f"Employee Hired!\nEmployee ID: {emp_id}")
            if self.back_callback:
                self.back_callback()

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
