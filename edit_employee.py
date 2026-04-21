import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import sqlite3, os


class EditEmployeeForm(ctk.CTkFrame):
    def __init__(self, parent, employee_id, back_callback):
        super().__init__(parent, fg_color="#0e0f15")

        self.employee_id = employee_id
        self.back_callback = back_callback
        self.current_photo_path = None

        # ===================== FETCH EMPLOYEE =====================
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("SELECT * FROM employees WHERE id=?", (employee_id,))
        self.data = c.fetchone()
        conn.close()

        if not self.data:
            ctk.CTkLabel(self, text="Employee Not Found!", font=("Arial", 40), text_color="red").pack(expand=True)
            return

        # ===================== HEADER =====================
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=20)

        ctk.CTkButton(header, text="← Back to List", fg_color="#2f3546", hover_color="#475065",
                      font=("Arial", 18, "bold"), command=self.back_callback).pack(side="left", padx=10)

        ctk.CTkLabel(header, text="EDIT EMPLOYEE", font=("Montserrat", 46, "bold"),
                     text_color="#00e4ff").pack(pady=10)

        # ===================== SCROLL AREA =====================
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        # ===================== MAIN CARD =====================
        card = ctk.CTkFrame(scroll, fg_color="#1b1e2b", corner_radius=25)
        card.pack(padx=60, pady=40, fill="both", expand=True)

        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=2)

        # ===================== PHOTO BOX =====================
        photo_box = ctk.CTkFrame(card, fg_color="#262a38", corner_radius=20)
        photo_box.grid(row=0, column=0, sticky="n", padx=40, pady=40)

        self.photo_lbl = ctk.CTkLabel(photo_box, width=260, height=320,
                                      fg_color="#333848", text="Employee Photo",
                                      corner_radius=20, font=("Arial", 16))
        self.photo_lbl.pack(padx=20, pady=20)

        if self.data[10] and os.path.exists(self.data[10]):
            try:
                img = Image.open(self.data[10]).resize((260, 320))
                cimg = ctk.CTkImage(light_image=img, dark_image=img, size=(260, 320))
                self.photo_lbl.configure(image=cimg, text="")
                self.photo_lbl.image = cimg
                self.current_photo_path = self.data[10]
            except:
                pass

        ctk.CTkButton(photo_box, text="Change Photo", fg_color="#00b8ff", hover_color="#0091cc",
                      height=50, font=("Arial", 18, "bold"), command=self.change_photo).pack(pady=10)

        # ===================== FORM AREA =====================
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.grid(row=0, column=1, sticky="nsew", padx=40, pady=40)

        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=2)

        row = 0

        def add(label, widget):
            nonlocal row
            ctk.CTkLabel(form, text=label, font=("Arial", 18, "bold"), text_color="#d6d6d6").grid(
                row=row, column=0, sticky="w", pady=12
            )
            widget.grid(row=row, column=1, sticky="ew", pady=12)
            row += 1

        # ===================== FORM FIELDS =====================
        e_name = ctk.CTkEntry(form, height=50)
        e_name.insert(0, self.data[2])
        add("Full Name", e_name)

        e_email = ctk.CTkEntry(form, height=50)
        e_email.insert(0, self.data[3])
        add("Email", e_email)

        e_phone = ctk.CTkEntry(form, height=50)
        e_phone.insert(0, self.data[4])
        add("Phone No", e_phone)

        e_job = ctk.CTkEntry(form, height=50)
        e_job.insert(0, self.data[5])
        add("Job Title", e_job)

        e_dept = ctk.CTkEntry(form, height=50)
        e_dept.insert(0, self.data[8])
        add("Department", e_dept)

        e_join = ctk.CTkEntry(form, height=50)
        e_join.insert(0, self.data[6])
        add("Joining Date", e_join)

        e_salary = ctk.CTkEntry(form, height=50)
        e_salary.insert(0, self.data[7])
        add("Salary", e_salary)

        cb_status = ctk.CTkComboBox(form, values=["Active", "Inactive"], height=50)
        cb_status.set(self.data[11])
        add("Status", cb_status)

        # ===================== SAVE BUTTON =====================
        def save():
            conn = sqlite3.connect("students.db")
            c = conn.cursor()

            photo = self.current_photo_path or self.data[10]

            c.execute("""
                UPDATE employees SET
                full_name=?, email=?, phone=?, job_title=?, department=?, joining_date=?,
                salary=?, status=?, photo_path=?
                WHERE id=?
            """, (
                e_name.get(), e_email.get(), e_phone.get(), e_job.get(), e_dept.get(),
                e_join.get(), e_salary.get(), cb_status.get(), photo, self.employee_id
            ))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Employee Updated Successfully!")
            self.back_callback()

        ctk.CTkButton(card, text="SAVE CHANGES", fg_color="#27c557", hover_color="#1da745",
                      height=70, font=("Montserrat", 28, "bold"), command=save).grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=60, pady=30
        )

    # ===================== CHANGE PHOTO =====================
    def change_photo(self):
        file = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")])
        if file:
            img = Image.open(file).resize((260, 320))
            cimg = ctk.CTkImage(light_image=img, dark_image=img, size=(260, 320))
            self.photo_lbl.configure(image=cimg, text="")
            self.photo_lbl.image = cimg
            self.current_photo_path = file