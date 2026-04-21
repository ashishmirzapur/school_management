# edit_student.py  (PROFESSIONAL DASHBOARD DESIGN)
import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkcalendar import DateEntry
from PIL import Image
import sqlite3, os
from database import save_photo

BG_DARK = "#0b1120"
CARD_BG = "#111827"
CARD_INNER = "#1f2933"
LABEL = "#9ca3af"
TITLE = "#38bdf8"
BTN = "#22c55e"
BTN_H = "#16a34a"


class EditStudentForm(ctk.CTkFrame):

    def __init__(self, parent, student_id, back_callback):
        super().__init__(parent, fg_color=BG_DARK)
        self.student_id = student_id
        self.back_callback = back_callback
        self.entries = {}
        self.combos = {}
        self.photo_image = None
        self.current_photo_path = ""

        self.load_data()
        self.build_ui()

    # ================= LOAD DATA =================
    def load_data(self):
        conn = sqlite3.connect("students.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM students WHERE id=?", (self.student_id,))
        row = cur.fetchone()
        conn.close()

        if not row:
            messagebox.showerror("Error", "Student not found")
            return

        self.data = dict(row)

    # ================= UI =================
    def build_ui(self):

        # ===== HEADER =====
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 10))

        ctk.CTkButton(
            header, text="← Back",
            width=90,
            command=self.back_callback
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="Edit Student Profile",
            font=("Segoe UI", 30, "bold"),
            text_color=TITLE
        ).pack(side="left", padx=20)

        # ===== MAIN CARD =====
        card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=16)
        card.pack(fill="both", expand=True, padx=30, pady=20)

        # ===== LEFT (PHOTO) =====
        left = ctk.CTkFrame(card, fg_color=CARD_INNER, corner_radius=14)
        left.pack(side="left", fill="y", padx=20, pady=20)

        self.photo_label = ctk.CTkLabel(
            left, width=200, height=260,
            fg_color="#020617",
            text="Student Photo"
        )
        self.photo_label.pack(padx=20, pady=20)

        if self.data.get("photo_path") and os.path.exists(self.data["photo_path"]):
            img = Image.open(self.data["photo_path"]).resize((200, 260))
            self.photo_image = ctk.CTkImage(img, size=(200, 260))
            self.photo_label.configure(image=self.photo_image, text="")
            self.current_photo_path = self.data["photo_path"]

        ctk.CTkButton(
            left, text="Change Photo",
            width=160,
            command=self.change_photo
        ).pack(pady=(0, 20))

        # ===== RIGHT FORM =====
        right = ctk.CTkScrollableFrame(
            card, fg_color="transparent"
        )
        right.pack(side="right", fill="both", expand=True, padx=10, pady=20)

        def add(label, widget):
            ctk.CTkLabel(
                right, text=label, text_color=LABEL
            ).pack(anchor="w", pady=(10, 0))
            widget.pack(fill="x", pady=4)

        # ---- BASIC DETAILS ----
        ctk.CTkLabel(
            right, text="Basic Information",
            font=("Segoe UI", 20, "bold"),
            text_color=TITLE
        ).pack(anchor="w", pady=(0, 10))

        fields = [
            ("S.R. No", "sr_no"),
            ("Roll No", "roll_no"),
            ("Full Name", "name"),
            ("Father Name", "father_name"),
            ("Mother Name", "mother_name"),
            ("Phone", "phone"),
            ("Aadhaar No", "aadhaar_no"),
            ("PEN No", "pen_no"),
            ("APAAR ID", "apaar_id"),
            ("Address", "address"),
            ("Previous School", "previous_school"),
        ]

        for label, key in fields:
            e = ctk.CTkEntry(right, height=40)
            e.insert(0, self.data.get(key, "") or "")
            add(label, e)
            self.entries[key] = e

        # ---- ACADEMIC ----
        ctk.CTkLabel(
            right, text="Academic Details",
            font=("Segoe UI", 20, "bold"),
            text_color=TITLE
        ).pack(anchor="w", pady=(20, 10))

        combos = {
            "Class": ("class", ["NUR", "LKG", "UKG"] + [str(i) for i in range(1, 13)]),
            "Section": ("section", ["A", "B", "C", "D"]),
            "Gender": ("gender", ["Male", "Female", "Other"]),
            "Category": ("category", ["General", "OBC", "SC", "ST"]),
            "Nationality": ("nationality", ["Indian", "Other"]),
        }

        for label, (key, values) in combos.items():
            cb = ctk.CTkComboBox(right, values=values, height=40)
            cb.set(self.data.get(key) or values[0])
            add(label, cb)
            self.combos[key] = cb

        self.dob = DateEntry(right, date_pattern="yyyy-mm-dd")
        if self.data.get("dob"):
            try:
                self.dob.set_date(self.data["dob"])
            except:
                pass
        add("Date of Birth", self.dob)

        # ---- UPDATE BUTTON ----
        ctk.CTkButton(
            right,
            text="UPDATE STUDENT",
            height=48,
            fg_color=BTN,
            hover_color=BTN_H,
            font=("Segoe UI", 15, "bold"),
            command=self.update_student
        ).pack(pady=30)

    # ================= PHOTO =================
    def change_photo(self):
        file = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.png *.jpeg")]
        )
        if not file:
            return
        img = Image.open(file).resize((200, 260))
        self.photo_image = ctk.CTkImage(img, size=(200, 260))
        self.photo_label.configure(image=self.photo_image, text="")
        self.current_photo_path = file

    # ================= UPDATE =================
    def update_student(self):
        photo_path = self.data.get("photo_path")
        if self.current_photo_path and self.current_photo_path != photo_path:
            photo_path = save_photo(self.current_photo_path, self.data["admission_no"])

        conn = sqlite3.connect("students.db")
        cur = conn.cursor()
        cur.execute("""
            UPDATE students SET
                sr_no=?, roll_no=?, name=?, father_name=?, mother_name=?, phone=?,
                pen_no=?, apaar_id=?, aadhaar_no=?, address=?, previous_school=?,
                class=?, section=?, dob=?, nationality=?, category=?, gender=?,
                photo_path=?
            WHERE id=?
        """, (
            self.entries["sr_no"].get(),
            self.entries["roll_no"].get(),
            self.entries["name"].get(),
            self.entries["father_name"].get(),
            self.entries["mother_name"].get(),
            self.entries["phone"].get(),
            self.entries["pen_no"].get(),
            self.entries["apaar_id"].get(),
            self.entries["aadhaar_no"].get(),
            self.entries["address"].get(),
            self.entries["previous_school"].get(),
            self.combos["class"].get(),
            self.combos["section"].get(),
            str(self.dob.get_date()),
            self.combos["nationality"].get(),
            self.combos["category"].get(),
            self.combos["gender"].get(),
            photo_path,
            self.student_id
        ))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Student updated successfully")
        self.back_callback()
