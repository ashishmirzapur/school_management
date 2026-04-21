# student_profile.py

import customtkinter as ctk
from PIL import Image
import sqlite3, os, tempfile, webbrowser
from tkinter import messagebox

from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Spacer, Image as RLImage
)
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors


# ================= THEME =================
BG = "#0b1120"
CARD = "#111827"
SUB = "#1f2937"
TITLE = "#38bdf8"
TXT = "#d1d5db"


class StudentProfile(ctk.CTkFrame):

    def __init__(self, parent, student_id, back_callback=None):
        super().__init__(parent, fg_color=BG)
        self.pack(fill="both", expand=True)

        self.student_id = student_id
        self.back_callback = back_callback

        self.load_data()
        if not self.data:
            ctk.CTkLabel(
                self,
                text="Student Not Found",
                font=("Segoe UI", 28, "bold"),
                text_color="red"
            ).pack(expand=True)
            return

        self.build_scroll_ui()

    # ================= LOAD DATA =================
    def load_data(self):
        conn = sqlite3.connect("students.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT * FROM students WHERE id=?", (self.student_id,))
        row = cur.fetchone()
        conn.close()
        self.data = dict(row) if row else None

    # ================= SCROLL =================
    def build_scroll_ui(self):
        canvas = ctk.CTkCanvas(self, bg=BG, highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ctk.CTkScrollbar(self, orientation="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)

        self.content = ctk.CTkFrame(canvas, fg_color=BG)
        window_id = canvas.create_window((0, 0), window=self.content, anchor="nw")

        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfig(window_id, width=e.width)
        )

        self.content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.bind_all(
            "<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        )

        self.build_ui(self.content)

    # ================= UI =================
    def build_ui(self, root):

        header = ctk.CTkFrame(root, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=20)

        if self.back_callback:
            ctk.CTkButton(
                header, text="← Back", width=100,
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="STUDENT PROFILE",
            font=("Segoe UI", 34, "bold"),
            text_color=TITLE
        ).pack(side="left", padx=20)

        card = ctk.CTkFrame(root, fg_color=CARD, corner_radius=18)
        card.pack(fill="both", expand=True, padx=40, pady=20)
        card.grid_columnconfigure(1, weight=1)

        # PHOTO
        photo_box = ctk.CTkFrame(card, fg_color=SUB, corner_radius=16)
        photo_box.grid(row=0, column=0, padx=30, pady=30, sticky="n")

        photo_lbl = ctk.CTkLabel(
            photo_box, width=220, height=280,
            fg_color="#020617", text="Student Photo"
        )
        photo_lbl.pack(padx=20, pady=20)

        if self.data.get("photo_path") and os.path.exists(self.data["photo_path"]):
            try:
                img = Image.open(self.data["photo_path"]).resize((220, 280))
                cimg = ctk.CTkImage(img, size=(220, 280))
                photo_lbl.configure(image=cimg, text="")
                photo_lbl.image = cimg
            except:
                pass

        # DETAILS
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.grid(row=0, column=1, padx=20, pady=30, sticky="nsew")
        info.columnconfigure(1, weight=1)

        r = 0
        def add(label, value, color=TXT):
            nonlocal r
            ctk.CTkLabel(
                info, text=label,
                font=("Segoe UI", 16, "bold"),
                text_color="#9ca3af"
            ).grid(row=r, column=0, sticky="w", pady=6)

            ctk.CTkLabel(
                info, text=str(value) if value else "-",
                font=("Segoe UI", 16),
                text_color=color
            ).grid(row=r, column=1, sticky="w", pady=6)
            r += 1

        add("Admission No", self.data.get("admission_no"), "#38bdf8")
        add("S.R. No", self.data.get("sr_no"))
        add("Roll No", self.data.get("roll_no"))
        add("Name", self.data.get("name"), "#22c55e")
        add("Father Name", self.data.get("father_name"))
        add("Mother Name", self.data.get("mother_name"))
        add("Gender", self.data.get("gender"))
        add("DOB", self.data.get("dob"))
        add("Phone", self.data.get("phone"))
        add("Address", self.data.get("address"))
        add("Class", f"{self.data.get('class')} - {self.data.get('section')}", "#a78bfa")
        add("Previous School", self.data.get("previous_school"))
        add("Aadhaar No", self.data.get("aadhaar_no"))
        add("PEN No", self.data.get("pen_no"))
        add("APAAR ID", self.data.get("apaar_id"))
        add("Nationality", self.data.get("nationality"))
        add("Category", self.data.get("category"))

        # BUTTONS
        btns = ctk.CTkFrame(root, fg_color="transparent")
        btns.pack(pady=40)

        ctk.CTkButton(
            btns, text="PRINT PROFILE",
            fg_color="#0ea5e9",
            height=50, width=220,
            font=("Segoe UI", 16, "bold"),
            command=self.print_profile_pdf
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            btns, text="CLOSE",
            fg_color="#ef4444",
            height=50, width=180,
            font=("Segoe UI", 16, "bold"),
            command=self.back_callback
        ).pack(side="left", padx=20)

    # ================= PDF =================
    def print_profile_pdf(self):
        try:
            path = os.path.join(
                tempfile.gettempdir(),
                f"Admission_Form_{self.data.get('admission_no')}.pdf"
            )

            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
            LOGO = os.path.join(BASE_DIR, "src", "logo.png")

            def header(canvas, doc):
                w, h = A4

                if os.path.exists(LOGO):
                    canvas.drawImage(LOGO, 40, h - 90, 65, 65, mask="auto")

                canvas.setFont("Helvetica-Bold", 18)
                canvas.drawCentredString(
                    w / 2, h - 50,
                    "R.V.S. PUBLIC SCHOOL"
                )
                canvas.setFont("Helvetica", 12)
                canvas.drawCentredString(
                    w / 2, h - 70,
                    "(Co-ed. School Affiliated to UP Board, Prayagraj)"
                )

                canvas.setFont("Helvetica-Bold", 13)
                canvas.drawCentredString(
                    w / 2, h - 90,
                    "Student Details"
                )

                y = h - 95
                canvas.setLineWidth(3)
                canvas.setStrokeColor(colors.HexColor("#FF9933"))
                canvas.line(30, y, w - 30, y)
                canvas.setStrokeColor(colors.white)
                canvas.line(30, y - 4, w - 30, y - 4)
                canvas.setStrokeColor(colors.HexColor("#138808"))
                canvas.line(30, y - 8, w - 30, y - 8)

            def footer(canvas, doc):
                w, h = A4
                canvas.setLineWidth(0.8)
                canvas.setStrokeColor(colors.grey)
                canvas.line(30, 45, w - 30, 45)
                canvas.setFont("Helvetica", 9)
                canvas.setFillColor(colors.grey)
                canvas.drawCentredString(
                    w / 2, 30,
                    "Address: Azadnagar, Jalalabad, Shahjahanpur (U.P.) | Phone: 9026434888,9451105777"
                )

            doc = SimpleDocTemplate(
                path,
                pagesize=A4,
                leftMargin=30,
                rightMargin=30,
                topMargin=100,
                bottomMargin=60
            )

            elements = []

            photo = ""
            if self.data.get("photo_path") and os.path.exists(self.data["photo_path"]):
                photo = RLImage(self.data["photo_path"], 90, 110)

            top_table = Table([
                ["Student Name", self.data.get("name"), photo],
                ["DOB", self.data.get("dob"), ""],
                ["Gender", self.data.get("gender"), ""],
                ["Nationality", self.data.get("nationality"), ""],
            ], colWidths=[180, 280, 100], rowHeights=30)

            top_table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("SPAN", (2, 0), (2, 3)),
                ("ALIGN", (2, 0), (2, 3), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONT", (0, 0), (0, -1), "Helvetica-Bold"),
            ]))

            elements.append(top_table)
            elements.append(Spacer(1, 20))

            details_table = Table([
                ["Admission No", self.data.get("admission_no")],
                ["S.R. No", self.data.get("sr_no")],
                ["Roll No", self.data.get("roll_no")],
                ["Class", f"{self.data.get('class')} - {self.data.get('section')}"],
                ["Father Name", self.data.get("father_name")],
                ["Mother Name", self.data.get("mother_name")],
                ["Phone", self.data.get("phone")],
                ["Address", self.data.get("address")],
                ["Previous School", self.data.get("previous_school")],
                ["Aadhaar No", self.data.get("aadhaar_no")],
                ["PEN No", self.data.get("pen_no")],
                ["APAAR ID", self.data.get("apaar_id")],
                ["Category", self.data.get("category")],
            ], colWidths=[180, 380], rowHeights=28)

            details_table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("FONT", (0, 0), (0, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))

            elements.append(details_table)
            elements.append(Spacer(1, 45))

            sign = Table([
                ["_________________________", "_________________________"],
                ["Parent / Guardian Signature", "Principal Signature"],
            ], colWidths=[280, 280], rowHeights=[35, 20])

            sign.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONT", (0, 1), (-1, 1), "Helvetica-Bold"),
            ]))

            elements.append(sign)

            doc.build(
                elements,
                onFirstPage=lambda c, d: (header(c, d), footer(c, d)),
                onLaterPages=footer
            )

            webbrowser.open(path)

        except Exception as e:
            messagebox.showerror("PDF Error", str(e))
