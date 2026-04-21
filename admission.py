import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkcalendar import DateEntry
from PIL import Image
import sqlite3, os, tempfile, webbrowser, urllib.parse
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from database import save_photo

THEME_COLOR = "#00d4ff"
BG_DARK = "#0f0f1f"
CARD_BG = "#1a1a2e"
LABEL_COLOR = "#cccccc"
REQUIRED_COLOR = "#ff6b6b"
BTN_GREEN = "#33cc33"
BTN_GREEN_H = "#28a428"


class AdmissionForm(ctk.CTkScrollableFrame):

    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color=BG_DARK)
        self.back_callback = back_callback
        self.photo_image = None
        self.current_photo_path = ""
        self.entries = {}
        self.combos = {}
        self.build_ui()

    # ------------------------------------------------ UI
    def build_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=20)

        if self.back_callback:
            ctk.CTkButton(
                header, text="← Back",
                fg_color="#333355",
                hover_color="#222244",
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header, text="STUDENT ADMISSION FORM",
            font=("Montserrat", 34, "bold"),
            text_color=THEME_COLOR
        ).pack(pady=5)

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20)

        # ---------------- PHOTO
        left = ctk.CTkFrame(container, fg_color=CARD_BG, corner_radius=12)
        left.pack(side="left", padx=(0, 20))

        self.photo_label = ctk.CTkLabel(
            left, text="Click to Upload Photo",
            width=300, height=380,
            fg_color="#111827",
            text_color="#888"
        )
        self.photo_label.pack(padx=15, pady=15)
        self.photo_label.bind("<Button-1>", lambda e: self.browse_photo())

        ctk.CTkButton(
            left, text="Select Photo",
            fg_color=THEME_COLOR,
            hover_color="#00b6db",
            command=self.browse_photo
        ).pack(pady=10)

        # ---------------- FORM
        right = ctk.CTkFrame(container, fg_color=CARD_BG, corner_radius=12)
        right.pack(side="right", fill="both", expand=True)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(padx=20, pady=20, fill="both")

        row = 0
        fields = [
            "S.R. No", "Roll No", "Full Name*",
            "Father's Name", "Mother's Name",
            "Phone", "PEN No*", "APAAR ID*",
            "Aadhaar Number*", "Address*", "Previous School"
        ]

        for f in fields:
            ctk.CTkLabel(
                form, text=f,
                text_color=REQUIRED_COLOR if "*" in f else LABEL_COLOR
            ).grid(row=row, column=0, sticky="w", pady=6)

            e = ctk.CTkEntry(form, width=360)
            e.grid(row=row, column=1, pady=6)
            self.entries[f] = e
            row += 1

        dropdowns = {
            "Gender*": ["Male", "Female", "Other"],
            "Category*": ["General", "OBC", "SC", "ST"],
            "Nationality*": ["Indian", "Other"],
            "Class*": ["NUR", "LKG", "UKG"] + [str(i) for i in range(1, 13)],
            "Section*": ["A", "B", "C", "D"]
        }

        for k, v in dropdowns.items():
            ctk.CTkLabel(
                form, text=k, text_color=REQUIRED_COLOR
            ).grid(row=row, column=0, sticky="w", pady=6)

            cb = ctk.CTkComboBox(form, values=v, width=360)
            cb.set(v[0])
            cb.grid(row=row, column=1, pady=6)
            self.combos[k] = cb
            row += 1

        ctk.CTkLabel(
            form, text="Date of Birth *",
            text_color=REQUIRED_COLOR
        ).grid(row=row, column=0, sticky="w")

        self.dob = DateEntry(form, date_pattern="yyyy-mm-dd")
        self.dob.grid(row=row, column=1, pady=6)

        ctk.CTkButton(
            right, text="ADMIT STUDENT",
            height=50,
            fg_color=BTN_GREEN,
            hover_color=BTN_GREEN_H,
            command=self.save_admission
        ).pack(pady=20)

    # ------------------------------------------------ PHOTO
    def browse_photo(self):
        file = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.png *.jpeg")]
        )
        if not file:
            return
        img = Image.open(file).resize((300, 380))
        cimg = ctk.CTkImage(img, size=(300, 380))
        self.photo_label.configure(image=cimg, text="")
        self.photo_image = cimg
        self.current_photo_path = file

    # ------------------------------------------------ SAVE
    def save_admission(self):

        admission_no = "ADM" + datetime.now().strftime("%Y%m%d%H%M%S")
        photo_path = save_photo(self.current_photo_path, admission_no)

        conn = sqlite3.connect("students.db")
        c = conn.cursor()

        c.execute("""
        INSERT INTO students (
            admission_no, sr_no, roll_no, name,
            father_name, mother_name, gender, category,
            phone, aadhaar_no, pen_no, apaar_id,
            address, class, section, dob,
            admission_date, photo_path,
            nationality, previous_school, status
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            admission_no,
            self.entries["S.R. No"].get(),
            self.entries["Roll No"].get(),
            self.entries["Full Name*"].get(),
            self.entries["Father's Name"].get(),
            self.entries["Mother's Name"].get(),
            self.combos["Gender*"].get(),
            self.combos["Category*"].get(),
            self.entries["Phone"].get(),
            self.entries["Aadhaar Number*"].get(),
            self.entries["PEN No*"].get(),
            self.entries["APAAR ID*"].get(),
            self.entries["Address*"].get(),
            self.combos["Class*"].get(),
            self.combos["Section*"].get(),
            str(self.dob.get_date()),
            datetime.now().strftime("%Y-%m-%d"),
            photo_path,
            self.combos["Nationality*"].get(),
            self.entries["Previous School"].get(),
            "Active"
        ))

        conn.commit()
        conn.close()

        self.print_slip(admission_no)
        self.send_whatsapp(admission_no)

        messagebox.showinfo("Success", f"Admission Done\n{admission_no}")

    # ------------------------------------------------ PDF SLIP
    def print_slip(self, admission_no):

        path = os.path.join(tempfile.gettempdir(), f"{admission_no}.pdf")
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        LOGO = os.path.join(BASE_DIR, "src", "logo.png")

        def header(canvas, doc):
            w, h = A4
            if os.path.exists(LOGO):
                canvas.drawImage(LOGO, 40, h - 90, 65, 65, mask="auto")

            canvas.setFont("Helvetica-Bold", 18)
            canvas.drawCentredString(w / 2, h - 50, "R.V.S. PUBLIC SCHOOL")

            canvas.setFont("Helvetica", 12)
            canvas.drawCentredString(w / 2, h - 70, "(Co-ed. School Affiliated to UP Board, Pryagraj)")

            canvas.setFont("Helvetica", 10)
            canvas.drawCentredString(w / 2, h - 90, "Address:Azadnagar Jalalabad Shahjahanpur | Phone: 9026434888,9451105777")

            canvas.setStrokeColor(colors.orange)
            canvas.setLineWidth(3)
            canvas.line(40, h - 95, w - 40, h - 95)

            canvas.setStrokeColor(colors.green)
            canvas.line(40, h - 100, w - 40, h - 100)

        doc = SimpleDocTemplate(
            path, pagesize=A4,
            topMargin=120, leftMargin=36, rightMargin=36
        )

        styles = getSampleStyleSheet()
        elements = []

        data = [
            ["Admission No", admission_no],
            ["S.R. No", self.entries["S.R. No"].get()],
            ["Roll No", self.entries["Roll No"].get()],
            ["Name", self.entries["Full Name*"].get()],
            ["Class", f"{self.combos['Class*'].get()} - {self.combos['Section*'].get()}"],
            ["Nationality", self.combos["Nationality*"].get()],
            ["PEN No", self.entries["PEN No*"].get()],
            ["APAAR ID", self.entries["APAAR ID*"].get()],
        ]

        table = Table(data, colWidths=[160, 300])
        table.setStyle(TableStyle([
            ("GRID", (0,0), (-1,-1), 1, colors.black),
            ("BACKGROUND", (0,0), (0,-1), colors.whitesmoke),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 50))

        sign = Table(
            [["Student Sign", "", "Principal Sign"]],
            colWidths=[170, 60, 170]
        )
        sign.setStyle(TableStyle([
            ("LINEABOVE", (0,0), (0,0), 1, colors.black),
            ("LINEABOVE", (2,0), (2,0), 1, colors.black),
            ("ALIGN", (0,0), (-1,-1), "CENTER"),
            ("TOPPADDING", (0,0), (-1,-1), 20),
        ]))

        elements.append(sign)

        doc.build(elements, onFirstPage=header)
        webbrowser.open(path)

    # ------------------------------------------------ WHATSAPP
    def send_whatsapp(self, admission_no):
        phone = self.entries["Phone"].get().strip()
        if len(phone) < 10:
            return

        msg = f"""🎉 Admission Confirmed
Admission No: {admission_no}
Name: {self.entries['Full Name*'].get()}
Class: {self.combos['Class*'].get()}-{self.combos['Section*'].get()}
"""
        url = "https://wa.me/91" + phone + "?text=" + urllib.parse.quote(msg)
        webbrowser.open(url)
