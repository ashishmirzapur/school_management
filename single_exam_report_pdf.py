import sqlite3
import os
import sys
import time
import subprocess
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DB = "students.db"

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

LOGO_PATH = resource_path("src/logo.png")

def get_grade(percent):
    if percent >= 75:
        return "A"
    elif percent >= 60:
        return "B"
    elif percent >= 45:
        return "C"
    elif percent >= 33:
        return "D"
    return "F"


def generate_single_exam_report(student_id, exam_id):

    con = sqlite3.connect(DB)
    cur = con.cursor()

    # ===== STUDENT =====
    cur.execute(
        "SELECT name, class, section FROM students WHERE id=?",
        (student_id,)
    )
    student = cur.fetchone()
    if not student:
        con.close()
        return

    name, cls, sec = student

    # ===== EXAM =====
    cur.execute("SELECT name FROM exams WHERE id=?", (exam_id,))
    exam = cur.fetchone()
    if not exam:
        con.close()
        return

    exam_name = exam[0]

    # ===== MARKS =====
    cur.execute("""
        SELECT subject, marks
        FROM marks
        WHERE student_id=? AND exam_id=?
        ORDER BY subject
    """, (student_id, exam_id))
    rows = cur.fetchall()
    con.close()

    if not rows:
        return

    total = sum(m for _, m in rows)
    count = len(rows)
    percent = round((total / (count * 100)) * 100, 2)
    result = "PASS" if percent >= 33 else "FAIL"
    grade = get_grade(percent)

    # ===== PDF =====
    BASE_DIR = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(BASE_DIR, "single_exam_report.pdf")

    doc = SimpleDocTemplate(
        output_file,
        pagesize=A4,
        leftMargin=25,
        rightMargin=25,
        topMargin=25,
        bottomMargin=30
    )

    page_width, _ = A4
    usable_width = page_width - doc.leftMargin - doc.rightMargin

    styles = getSampleStyleSheet()
    elements = []

    # ===== HEADER =====
    logo = ""
    if os.path.exists(LOGO_PATH):
        try:
            logo = Image(LOGO_PATH, 60, 60)
        except:
            logo = ""
            print("Logo load error")
    else:
        print("Logo file missing:", LOGO_PATH)

    header = Table([
        [
            logo,
            Paragraph(
                "<b>R.V.S. PUBLIC SCHOOL</b><br/>Azadnagar, Jalalabad, Shahjahanpur (U.P.)",
                ParagraphStyle("school", alignment=1, fontSize=12)
            ),
            ""
        ]
    ], colWidths=[70, usable_width - 140, 70])

    elements.append(header)
    elements.append(Spacer(1, 10))

    # ===== TITLE =====
    elements.append(Paragraph(
        "<b>SINGLE EXAM REPORT</b>",
        ParagraphStyle("title", fontSize=16, alignment=1)
    ))
    elements.append(Spacer(1, 12))

    # ===== STUDENT INFO =====
    info_data = [
        ["Student Name", name, "Class / Section", f"{cls}-{sec}"],
        ["Exam Name", exam_name, "Result", result],
    ]

    info_table = Table(info_data, colWidths=[
        usable_width * 0.18,
        usable_width * 0.32,
        usable_width * 0.18,
        usable_width * 0.32,
    ])

    info_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.8, colors.black),
        ("BACKGROUND", (0,0), (-1,0), colors.whitesmoke),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
    ]))

    elements.append(info_table)
    elements.append(Spacer(1, 16))

    # ===== MARKS =====
    table_data = [["Subject", "Marks"]]

    for subject, marks in rows:
        table_data.append([subject, marks])

    table_data.append(["TOTAL", total])
    table_data.append(["PERCENTAGE", f"{percent}%"])
    table_data.append(["GRADE", grade])

    marks_table = Table(table_data, colWidths=[
        usable_width * 0.65,
        usable_width * 0.35
    ], repeatRows=1)

    marks_table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.8, colors.black),
        ("BACKGROUND", (0,0), (-1,0), colors.lightgrey),
        ("FONT", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONT", (0,-3), (-1,-1), "Helvetica-Bold"),
        ("ALIGN", (1,1), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))

    elements.append(marks_table)
    elements.append(Spacer(1, 14))

    # ===== REMARK =====
    remark = "Good performance." if percent >= 60 else "Needs improvement."

    elements.append(Paragraph(
        f"<b>Teacher Remark:</b> {remark}",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 30))

    # ===== SIGN =====
    sign_table = Table([
        ["Class Teacher", "", "Principal"]
    ], colWidths=[usable_width*0.3, usable_width*0.4, usable_width*0.3])

    sign_table.setStyle(TableStyle([
        ("LINEABOVE", (0,0), (0,0), 0.8, colors.black),
        ("LINEABOVE", (2,0), (2,0), 0.8, colors.black),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ]))

    elements.append(sign_table)

    # ===== BUILD =====
    doc.build(elements)

    # ===== OPEN =====
    if sys.platform.startswith("win"):
        time.sleep(1)
        subprocess.Popen(['start', '', output_file], shell=True)