# timetable.py
# Period-wise Time Table + Class-wise Printable PDF
# Class: Nursery to 12 | Section: A to D

import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3, tempfile, os, webbrowser
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

DB = "students.db"


class TimeTablePage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.pack(fill="both", expand=True)

        self.back_callback = back_callback

        self.init_db()
        self.build_ui()
        self.load_dropdowns()
        self.load_data()

    # ================= DB =================
    def get_conn(self):
        return sqlite3.connect(DB)

    def init_db(self):
        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS timetable (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class TEXT,
                section TEXT,
                day TEXT,
                period TEXT,
                subject TEXT,
                teacher TEXT
            )
        """)
        conn.commit()
        conn.close()

    # ================= UI =================
    def build_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)

        if self.back_callback:
            ctk.CTkButton(
                header, text="← Back", width=100,
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="📅 PERIOD WISE TIME TABLE",
            font=("Arial", 28, "bold"),
            text_color="#38bdf8"
        ).pack(side="left", padx=20)

        # ---------- FORM ----------
        form = ctk.CTkFrame(self, fg_color="#111827", corner_radius=18)
        form.pack(fill="x", padx=30, pady=10)

        self.class_var = ctk.StringVar()
        self.section_var = ctk.StringVar()
        self.day_var = ctk.StringVar()
        self.period_var = ctk.StringVar()
        self.subject_var = ctk.StringVar()
        self.teacher_var = ctk.StringVar()

        classes = [
            "Nursery", "LKG", "UKG",
            "1", "2", "3", "4", "5", "6",
            "7", "8", "9", "10", "11", "12"
        ]

        sections = ["A", "B", "C", "D"]

        self.class_dd = ctk.CTkOptionMenu(form, variable=self.class_var, values=classes)
        self.section_dd = ctk.CTkOptionMenu(form, variable=self.section_var, values=sections)
        self.day_dd = ctk.CTkOptionMenu(
            form, variable=self.day_var,
            values=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        )
        self.period_dd = ctk.CTkOptionMenu(
            form, variable=self.period_var,
            values=[f"Period {i}" for i in range(1, 9)]
        )
        self.subject_dd = ctk.CTkOptionMenu(form, variable=self.subject_var, values=["Loading"])
        self.teacher_dd = ctk.CTkOptionMenu(form, variable=self.teacher_var, values=["Loading"])

        widgets = [
            ("Class", self.class_dd),
            ("Section", self.section_dd),
            ("Day", self.day_dd),
            ("Period", self.period_dd),
            ("Subject", self.subject_dd),
            ("Teacher", self.teacher_dd),
        ]

        for i, (lbl, w) in enumerate(widgets):
            ctk.CTkLabel(
                form, text=lbl,
                font=("Arial", 14, "bold")
            ).grid(row=i // 3, column=(i % 3) * 2, padx=10, pady=10, sticky="e")
            w.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=10, pady=10)

        ctk.CTkButton(
            form,
            text="➕ Save Time Table",
            height=40,
            fg_color="#22c55e",
            font=("Arial", 15, "bold"),
            command=self.save_timetable
        ).grid(row=2, column=0, columnspan=6, pady=15)

        # ---------- ACTION ----------
        action = ctk.CTkFrame(self, fg_color="transparent")
        action.pack(fill="x", padx=30)

        ctk.CTkButton(
            action,
            text="🖨️ Print Class Time Table (PDF)",
            fg_color="#0ea5e9",
            height=40,
            command=self.print_class_pdf
        ).pack(side="right")

        # ---------- TABLE ----------
        table_frame = ctk.CTkFrame(self, fg_color="#020617")
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)

        cols = ("Class", "Section", "Day", "Period", "Subject", "Teacher")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")

        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)

        self.tree.pack(fill="both", expand=True)

    # ================= DROPDOWNS =================
    def load_dropdowns(self):
        conn = self.get_conn()
        cur = conn.cursor()

        # Subject = Employee Department
        cur.execute("SELECT DISTINCT department FROM employees WHERE department IS NOT NULL")
        subjects = [r[0] for r in cur.fetchall()]
        self.subject_dd.configure(values=subjects or ["N/A"])
        if subjects:
            self.subject_var.set(subjects[0])

        # Teacher Name
        cur.execute("SELECT full_name FROM employees WHERE status='Active'")
        teachers = [r[0] for r in cur.fetchall()]
        self.teacher_dd.configure(values=teachers or ["N/A"])
        if teachers:
            self.teacher_var.set(teachers[0])

        conn.close()

    # ================= DATA =================
    def load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("SELECT class, section, day, period, subject, teacher FROM timetable")
        for row in cur.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def save_timetable(self):
        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO timetable
            (class, section, day, period, subject, teacher)
            VALUES (?,?,?,?,?,?)
        """, (
            self.class_var.get(),
            self.section_var.get(),
            self.day_var.get(),
            self.period_var.get(),
            self.subject_var.get(),
            self.teacher_var.get()
        ))
        conn.commit()
        conn.close()
        self.load_data()
        messagebox.showinfo("Saved", "Time Table saved successfully")

    # ================= PDF =================
    
    # ================= PDF =================

    def print_class_pdf(self):

        cls = self.class_var.get()
        sec = self.section_var.get()

        if not cls or not sec:
            messagebox.showwarning("Required", "Select Class & Section")
            return

        conn = self.get_conn()
        cur = conn.cursor()

        cur.execute("""
            SELECT day, period, subject
            FROM timetable
            WHERE class=? AND section=?
        """, (cls, sec))

        rows = cur.fetchall()
        conn.close()

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        periods = [f"Period {i}" for i in range(1, 9)]

        grid = [["Day"] + periods]

        for d in days:
            row = [d]
            for p in periods:
                sub = next((r[2] for r in rows if r[0] == d and r[1] == p), "")
                row.append(sub)
            grid.append(row)

        path = os.path.join(
            tempfile.gettempdir(),
            f"TimeTable_Class_{cls}_Sec_{sec}.pdf"
        )

        doc = SimpleDocTemplate(path, pagesize=A4)
        styles = getSampleStyleSheet()

        school_name = "R.V.S. PUBLIC SCHOOL"
        address = "Azadnagar, Jalalabad, Shahjahanpur (U.P.)"

        elements = []

        header = f"""
        <para align='center'>
        <font size=22><b>{school_name}</b></font><br/>
        <font size=12>{address}</font><br/><br/>
        <font size=14><b>Class {cls} - Section {sec} Time Table</b></font>
        </para>
        """

        elements.append(Paragraph(header, styles["Normal"]))
        elements.append(Spacer(1, 20))

        table = Table(grid, repeatRows=1, hAlign="CENTER")

        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),

            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),

            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("BOTTOMPADDING", (0,0), (-1,0), 10),
            ("TOPPADDING", (0,0), (-1,0), 10),

         ]))

        elements.append(table)

        doc.build(elements)

        webbrowser.open(path)