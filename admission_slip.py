# admission_slip.py
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
import tempfile, os, webbrowser
from datetime import datetime


# ================= PATH =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "src", "logo.png")


def draw_header(canvas, doc):
    """
    HEADER DRAWN USING CANVAS (MOST RELIABLE)
    """
    width, height = A4

    # ---- LOGO (LEFT) ----
    if os.path.exists(LOGO_PATH):
        try:
            canvas.drawImage(
                LOGO_PATH,
                20 * mm,
                height - 40 * mm,
                width=25 * mm,
                height=25 * mm,
                preserveAspectRatio=True,
                mask="auto"
            )
        except Exception as e:
            print("Logo draw error:", e)

    # ---- SCHOOL NAME ----
    canvas.setFont("Helvetica-Bold", 16)
    canvas.drawCentredString(
        width / 2,
        height - 25 * mm,
        "R.V.S. PUBLIC SCHOOL"
    )

    canvas.setFont("Helvetica", 10)
    canvas.drawCentredString(
        width / 2,
        height - 31 * mm,
        "Address:Azadnagar Jalalabad Shahjahanpur | Phone: 9026434888,9451105777"
    )

    # ---- TRI COLOR LINE ----
    canvas.setStrokeColor(colors.orange)
    canvas.setLineWidth(3)
    canvas.line(20 * mm, height - 36 * mm, width - 20 * mm, height - 36 * mm)

    canvas.setStrokeColor(colors.green)
    canvas.line(20 * mm, height - 39 * mm, width - 20 * mm, height - 39 * mm)


def generate_admission_slip(student: dict):

    file_path = os.path.join(
        tempfile.gettempdir(),
        f"Admission_{student.get('admission_no','')}.pdf"
    )

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=110,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    elements = []

    # ================= STUDENT TABLE =================
    data = [
        ["Admission No", student.get("admission_no", "")],
        ["S.R. No", student.get("sr_no", "")],
        ["Roll No", student.get("roll_no", "")],
        ["Name", student.get("name", "")],
        ["Class", f"{student.get('class','')} - {student.get('section','')}"],
        ["Nationality", student.get("nationality", "")],
        ["PEN No", student.get("pen_no", "")],
        ["APAAR ID", student.get("apaar_id", "")],
    ]

    table = Table(data, colWidths=[160, 300])
    table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,0), (0,-1), colors.whitesmoke),
        ("FONT", (0,0), (-1,-1), "Helvetica", 10),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 40))

    # ================= SIGN =================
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

    # ================= BUILD =================
    doc.build(
        elements,
        onFirstPage=draw_header,
        onLaterPages=draw_header
    )

    webbrowser.open(file_path)
