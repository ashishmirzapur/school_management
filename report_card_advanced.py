import sqlite3
import os
import tempfile
import webbrowser
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DB = "students.db"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "src", "logo.png")

def generate_full_report_card(student_id):

    con = sqlite3.connect(DB)
    cur = con.cursor()

    # ---------- STUDENT ----------
    cur.execute(
        "SELECT name, class, section FROM students WHERE id=?",
        (student_id,)
    )
    row = cur.fetchone()
    if not row:
        con.close()
        return False

    name, cls, sec = row
    academic_year = "2024-25"

    # ---------- EXAMS ----------
    cur.execute("""
        SELECT DISTINCT e.id, e.name
        FROM exams e
        JOIN marks m ON m.exam_id = e.id
        WHERE m.student_id=?
        ORDER BY e.id
    """, (student_id,))
    exams = cur.fetchall()

    exam_ids = [e[0] for e in exams]
    exam_names = [e[1] for e in exams]

    # ---------- MARKS ----------
    cur.execute("""
        SELECT subject, exam_id, marks
        FROM marks
        WHERE student_id=?
    """, (student_id,))
    rows = cur.fetchall()
    con.close()

    subjects = {}
    for subject, exam_id, marks in rows:
        subjects.setdefault(subject, {})[exam_id] = marks

    # ---------- PDF ----------
    pdf_path = os.path.join(
        tempfile.gettempdir(),
        f"ReportCard_{student_id}.pdf"
    )

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=25,
        rightMargin=25,
        topMargin=30,
        bottomMargin=25
    )

    page_width, _ = A4
    usable_width = page_width - doc.leftMargin - doc.rightMargin

    styles = getSampleStyleSheet()
    elements = []

    # ---------- HEADER ----------
    if os.path.exists(LOGO_PATH):
        logo = Image(LOGO_PATH, width=60, height=60)
    else:
        logo = ""

    header = Table([
        [
            logo,
            Paragraph(
                """
                <para align='center'>
                <b><font size=18>R.V.S. PUBLIC SCHOOL</font></b><br/>
                <font size=11>Azadnagar, Jalalabad, Shahjahanpur (U.P.)</font><br/>
                <font size=10>(Affiliated to UP Board, Prayagraj)</font><br/>
                <font size=10>Phone: 9026434888, 9451105777</font>
                </para>
                """,
                ParagraphStyle("school", alignment=1)
            )
        ]
    ], colWidths=[80, usable_width - 80])

    header.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE")
    ]))

    elements.append(header)
    elements.append(Spacer(1, 15))

    # ---------- TITLE ----------
    elements.append(Paragraph(
        "<b>REPORT CARD</b>",
        ParagraphStyle("title", fontSize=18, alignment=1)
    ))
    elements.append(Spacer(1, 15))

    # ---------- INFO ----------
    info = Table([
        ["Student Name", name, "Class / Section", f"{cls}-{sec}"],
        ["Academic Year", academic_year, "Final Grade", ""],
    ], colWidths=[
        usable_width * 0.18,
        usable_width * 0.32,
        usable_width * 0.18,
        usable_width * 0.32
    ])

    info.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.7, colors.black),
        ("BACKGROUND", (0,0), (-1,0), colors.whitesmoke),
        ("FONT", (0,0), (-1,0), "Helvetica-Bold"),
    ]))

    elements.append(info)
    elements.append(Spacer(1, 18))

    # ---------- MARKS ----------
    header_row = ["Subject"] + exam_names + ["Total", "Grade"]
    table_data = [header_row]

    grand_total = 0
    max_total = len(exam_ids) * 100 * len(subjects)

    for subject, exam_marks in subjects.items():
        row = [subject]
        total = 0

        for eid in exam_ids:
            m = exam_marks.get(eid, "")
            row.append(m)
            if isinstance(m, int):
                total += m

        percent = (total / (len(exam_ids) * 100)) * 100 if exam_ids else 0

        if percent >= 75:
            grade = "A"
        elif percent >= 60:
            grade = "B"
        elif percent >= 40:
            grade = "C"
        else:
            grade = "F"

        row.extend([total, grade])
        table_data.append(row)
        grand_total += total

    overall_percent = (grand_total / max_total) * 100 if max_total else 0

    final_grade = (
        "A" if overall_percent >= 75 else
        "B" if overall_percent >= 60 else
        "C" if overall_percent >= 40 else "F"
    )

    table_data.append(
        ["GRAND TOTAL"] + [""] * len(exam_ids) + [grand_total, final_grade]
    )

    col_widths = [
        usable_width * 0.28
    ] + [usable_width * (0.42 / len(exam_ids))] * len(exam_ids) + [
        usable_width * 0.15,
        usable_width * 0.15
    ]

    table = Table(table_data, colWidths=col_widths, repeatRows=1)

    table.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.7, colors.black),
        ("BACKGROUND", (0,0), (-1,0), colors.lightblue),
        ("FONT", (0,0), (-1,0), "Helvetica-Bold"),
        ("ALIGN", (1,1), (-1,-1), "CENTER"),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 18))

    # ---------- PERCENT ----------
    elements.append(Paragraph(
        f"<b>Overall Percentage:</b> {round(overall_percent,1)}%",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 40))

    # ---------- SIGN ----------
    sign = Table([
        ["Class Teacher", "", "Principal"]
    ], colWidths=[
        usable_width * 0.30,
        usable_width * 0.40,
        usable_width * 0.30
    ])

    sign.setStyle(TableStyle([
        ("LINEABOVE", (0,0), (0,0), 1, colors.black),
        ("LINEABOVE", (2,0), (2,0), 1, colors.black),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ]))

    elements.append(sign)

    # ---------- BUILD ----------
    doc.build(elements)
    webbrowser.open_new(pdf_path)

    return True