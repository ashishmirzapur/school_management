import customtkinter as ctk
from PIL import Image
import sqlite3
import os
import tempfile
import webbrowser
from tkinter import messagebox
from appointment_letter import open_appointment_letter as generate_appointment_letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Spacer,
    Image as RLImage
)
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors


class EmployeeProfile(ctk.CTkFrame):

    def __init__(self, parent, employee_id, back_callback=None):
        super().__init__(parent, fg_color="#0e0f15")
        self.pack(fill="both", expand=True)

        self.employee_id = employee_id
        self.back_callback = back_callback

        # ================= FETCH DATA =================
        conn = sqlite3.connect("students.db")
        cur = conn.cursor()

        cur.execute("PRAGMA table_info(employees)")
        columns = [c[1] for c in cur.fetchall()]

        cur.execute("SELECT * FROM employees WHERE id=?", (employee_id,))
        row = cur.fetchone()
        conn.close()

        if not row:
            ctk.CTkLabel(
                self,
                text="Employee Not Found!",
                font=("Arial", 30),
                text_color="red"
            ).pack(expand=True)
            return

        self.data = dict(zip(columns, row))

        # ---------- SAFE GET ----------
        def get(*keys, default=""):
            for k in keys:
                if k in self.data and self.data[k] not in (None, ""):
                    return self.data[k]
            return default

        self.get = get

        # ================= HEADER =================
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=20)

        if back_callback:
            ctk.CTkButton(
                header, text="← Back",
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="EMPLOYEE PROFILE",
            font=("Montserrat", 40, "bold"),
            text_color="#00e4ff"
        ).pack(pady=10)

        # ================= SCROLL =================
        scroll = ctk.CTkScrollableFrame(self)
        scroll.pack(fill="both", expand=True)

        card = ctk.CTkFrame(scroll, fg_color="#1b1e2b", corner_radius=20)
        card.pack(padx=60, pady=40, fill="both", expand=True)

        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=2)

        # ================= PHOTO =================
        photo_box = ctk.CTkFrame(card, fg_color="#262a38", corner_radius=18)
        photo_box.grid(row=0, column=0, padx=40, pady=40, sticky="n")

        self.photo_lbl = ctk.CTkLabel(
            photo_box,
            width=260,
            height=320,
            fg_color="#333848",
            text="Employee Photo"
        )
        self.photo_lbl.pack(padx=20, pady=20)

        photo_path = get("photo_path", "photo", "image")
        if photo_path and os.path.exists(photo_path):
            try:
                img = Image.open(photo_path).resize((260, 320))
                cimg = ctk.CTkImage(img, size=(260, 320))
                self.photo_lbl.configure(image=cimg, text="")
                self.photo_lbl.image = cimg
            except:
                pass

        # ================= INFO =================
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.grid(row=0, column=1, padx=40, pady=40, sticky="nsew")

        row_i = 0
        def add(label, value, color="#d6d6d6"):
            nonlocal row_i
            ctk.CTkLabel(
                info, text=f"{label} :",
                font=("Arial", 16, "bold"),
                text_color="#aab6d1"
            ).grid(row=row_i, column=0, sticky="w", pady=8)

            ctk.CTkLabel(
                info, text=value,
                font=("Arial", 16),
                text_color=color
            ).grid(row=row_i, column=1, sticky="w", pady=8)

            row_i += 1

        add("Employee ID", get("employee_id"), "#00eaff")
        add("Name", get("full_name", "name"), "#00ff99")
        add("Email", get("email"))
        add("Phone", get("phone"))
        add("Job Title", get("job_title"))
        add("Department", get("department"))
        add("Joining Date", get("joining_date"))
        add("Salary", f"₹ {get('salary')}")
        add("Status", get("status"))

        # ================= BUTTONS =================
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=2, column=0, columnspan=2, pady=30)

        ctk.CTkButton(
            btns,
            text="PRINT PROFILE",
            fg_color="#00b8ff",
            height=55,
            font=("Montserrat", 22, "bold"),
            command=self.print_pdf
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            btns,
            text="PRINT APPOINTMENT LETTER",
            fg_color="#22c55e",
            height=55,
            font=("Montserrat", 20, "bold"),
            command=self.open_appointment_letter
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            btns,
            text="CLOSE",
            fg_color="#ff4c4c",
            height=55,
            font=("Montserrat", 22, "bold"),
            command=self.back_callback
        ).pack(side="left", padx=20)

    # ================= OPEN APPOINTMENT LETTER =================
    def open_appointment_letter(self):
        try:
            generate_appointment_letter(self.employee_id)
        except Exception as e:
            messagebox.showerror(
                "Appointment Letter Error",
                str(e)
            )
    # ================= PDF PRINT =================
    def print_pdf(self):
        try:
            path = os.path.join(
                tempfile.gettempdir(),
                f"Employee_Profile_{self.employee_id}.pdf"
            )

            BASE_DIR = os.path.dirname(os.path.abspath(__file__))
            LOGO = os.path.join(BASE_DIR, "src", "logo.png")

            def header(canvas, doc):
                w, h = A4

                if os.path.exists(LOGO):
                    canvas.drawImage(LOGO, 30, h - 80, 55, 55, mask="auto")

                canvas.setFont("Helvetica-Bold", 16)
                canvas.drawCentredString(w / 2, h - 45, "EMPLOYEE PROFILE")

                canvas.setFont("Helvetica-Bold", 12)
                canvas.drawCentredString(
                    w / 2, h - 65,
                    "R.V.S. PUBLIC SCHOOL"
                )
                canvas.setFont("Helvetica", 10)
                canvas.drawCentredString(
                    w / 2, h - 80,
                    "(Co-ed. School Affiliated to UP Board, Pryagraj)"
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
                canvas.setFont("Helvetica", 9)
                canvas.setFillColor(colors.grey)
                canvas.drawCentredString(
                    A4[0] / 2, 30,
                    "Address:Azadnagar Jalalabad Shahjahanpur | Phone: 9026434888,9451105777"
                )

            doc = SimpleDocTemplate(
                path,
                pagesize=A4,
                leftMargin=30,
                rightMargin=30,
                topMargin=100,
                bottomMargin=60
            )

            g = self.get
            elements = []

            photo = ""
            if g("photo_path") and os.path.exists(g("photo_path")):
                photo = RLImage(g("photo_path"), 90, 110)

            top_table = Table([
                ["Employee ID", g("employee_id"), photo],
                ["Name", g("full_name", "name"), ""],
                ["Designation", g("job_title"), ""],
                ["Department", g("department"), ""],
            ], colWidths=[180, 280, 100], rowHeights=28)

            top_table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("SPAN", (2, 0), (2, 3)),
                ("ALIGN", (2, 0), (2, 3), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONT", (0, 0), (0, -1), "Helvetica-Bold"),
            ]))

            elements.append(top_table)
            elements.append(Spacer(1, 20))

            details = Table([
                ["Email", g("email")],
                ["Phone", g("phone")],
                ["Joining Date", g("joining_date")],
                ["Salary", f"INR {g('salary')}"],
                ["Status", g("status")],
            ], colWidths=[180, 380], rowHeights=28)

            details.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 1, colors.black),
                ("FONT", (0, 0), (0, -1), "Helvetica-Bold"),
            ]))

            elements.append(details)
            elements.append(Spacer(1, 45))

            sign = Table([
                ["_________________________", "_________________________"],
                ["Employee Signature", "Authorized Signature"],
            ], colWidths=[260, 260])

            sign.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONT", (0, 1), (-1, 1), "Helvetica-Bold"),
            ]))

            elements.append(sign)

            doc.build(
                elements,
                onFirstPage=lambda c, d: (header(c, d), footer(c, d)),
                onLaterPages=lambda c, d: (header(c, d), footer(c, d))
            )

            webbrowser.open(path)

        except Exception as e:
            messagebox.showerror("PDF Error", str(e))
