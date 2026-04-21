from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import os, tempfile, webbrowser, sqlite3
from datetime import datetime

DB = "students.db"


# ================= FETCH EMPLOYEE =================
def fetch_employee(employee_id):

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("PRAGMA table_info(employees)")
    columns = [c[1] for c in cur.fetchall()]

    cur.execute("SELECT * FROM employees WHERE id=?", (employee_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    data = dict(zip(columns, row))

    def get(*keys, default=""):
        for k in keys:
            if k in data and data[k] not in (None, ""):
                return data[k]
        return default

    return {
        "name": get("full_name", "name"),
        "designation": get("job_title"),
        "department": get("department"),
        "joining_date": get("joining_date"),
        "salary": get("salary"),
        "status": get("status", default="Confirmed")
    }


# ================= MAIN FUNCTION =================
def open_appointment_letter(employee_id):

    employee = fetch_employee(employee_id)
    if not employee:
        raise Exception("Employee not found")

    letter_no = f"RVS/APPT/{employee_id}"
    today = datetime.today().strftime("%d-%m-%Y")

    file_path = os.path.join(
        tempfile.gettempdir(),
        f"Appointment_Letter_{employee.get('name','Employee')}.pdf"
    )

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    LOGO = os.path.join(BASE_DIR, "src", "logo.png")

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=120,
        bottomMargin=70
    )

    styles = getSampleStyleSheet()
    normal = styles["Normal"]

    elements = []

    # ===== Letter Number and Date =====
    letter_info = Table([
        ["", f"Letter No: {letter_no}"],
        ["", f"Date: {today}"]
    ], colWidths=[350,150])

    letter_info.setStyle(TableStyle([
        ("ALIGN",(1,0),(1,-1),"RIGHT"),
        ("FONT",(1,0),(1,-1),"Helvetica-Bold")
    ]))

    elements.append(letter_info)
    elements.append(Spacer(1,20))

    # ===== Title =====
    elements.append(Paragraph(
        "<b><u>APPOINTMENT CONFIRMATION LETTER</u></b>",
        ParagraphStyle("title", parent=styles["Title"], alignment=1)
    ))

    elements.append(Spacer(1,30))

    # ===== To Section =====
    elements.append(Paragraph(
        f"""
        <b>To,</b><br/>
        {employee['name']}<br/>
        {employee['designation']}<br/><br/>
        """,
        normal
    ))

    elements.append(Paragraph(
        "<b>Subject: Appointment Confirmation</b><br/><br/>",
        normal
    ))

    elements.append(Paragraph(
        f"""
        Dear <b>{employee['name']}</b>,<br/><br/>

        We are pleased to inform you that you have been appointed as
        <b>{employee['designation']}</b> in the
        <b>{employee['department']}</b> department at
        <b>R.V.S. PUBLIC SCHOOL</b> with effect from
        <b>{employee['joining_date']}</b>.
        """,
        normal
    ))

    elements.append(Spacer(1,20))

    # ===== Employee Details Table =====
    details = Table([
        ["Designation", employee["designation"]],
        ["Department", employee["department"]],
        ["Date of Joining", employee["joining_date"]],
        ["Monthly Salary", f"INR {employee['salary']}"],
        ["Employment Status", employee["status"]]
    ], colWidths=[200,260])

    details.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),1,colors.black),
        ("FONT",(0,0),(0,-1),"Helvetica-Bold"),
        ("LEFTPADDING",(0,0),(-1,-1),8),
        ("RIGHTPADDING",(0,0),(-1,-1),8)
    ]))

    elements.append(details)
    elements.append(Spacer(1,50))

    # ===== Signatures =====
    sign = Table([
        ["_________________________", "_________________________"],
        ["Authorized Signatory", "Employee Signature"]
    ], colWidths=[250,250])

    sign.setStyle(TableStyle([
        ("ALIGN",(0,0),(-1,-1),"CENTER"),
        ("FONT",(0,1),(-1,1),"Helvetica-Bold")
    ]))

    elements.append(sign)

    # ================= HEADER + FOOTER =================
    def header_footer(canvas, doc):
        w, h = A4

        if os.path.exists(LOGO):
            canvas.drawImage(LOGO, 40, h - 90, 55, 55, mask="auto")

        canvas.setFont("Helvetica-Bold",18)
        canvas.drawCentredString(w/2, h-50, "R.V.S. PUBLIC SCHOOL")

        canvas.setFont("Helvetica",10)
        canvas.drawCentredString(
            w/2, h-68,
            "(Co-ed. School Affiliated to UP Board, Prayagraj)"
        )

        # Tricolor line
        y = h-90
        canvas.setLineWidth(3)

        canvas.setStrokeColor(colors.HexColor("#FF9933"))
        canvas.line(30,y,w-30,y)

        canvas.setStrokeColor(colors.white)
        canvas.line(30,y-4,w-30,y-4)

        canvas.setStrokeColor(colors.HexColor("#138808"))
        canvas.line(30,y-8,w-30,y-8)

        # Footer
        canvas.setLineWidth(0.8)
        canvas.setStrokeColor(colors.grey)
        canvas.line(30,50,w-30,50)

        canvas.setFont("Helvetica",9)
        canvas.setFillColor(colors.grey)

        canvas.drawCentredString(
            w/2,35,
            "Azadnagar Jalalabad Shahjahanpur (U.P.)"
        )

        canvas.drawCentredString(
            w/2,22,
            "Phone: 9026434888,9451105777"
        )

    doc.build(
        elements,
        onFirstPage=header_footer,
        onLaterPages=header_footer
    )

    webbrowser.open(file_path)

