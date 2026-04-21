import customtkinter as ctk
import sqlite3
from tkinter import messagebox

# ✅ PDF modules
from single_exam_report_pdf import generate_single_exam_report
from report_card_advanced import generate_full_report_card

DB = "students.db"


def get_connection():
    return sqlite3.connect(DB, timeout=10)


class ReportCardPage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f172a")
        self.back_callback = back_callback

        self.build_ui()
        self.load_academic_years()
        self.load_classes()

    # ================= UI =================
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=15)

        ctk.CTkLabel(
            header,
            text="STUDENT REPORT CARD",
            font=("Montserrat", 30, "bold"),
            text_color="#22d3ee"
        ).pack(side="left")

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="← Back",
                width=120,
                command=self.back_callback
            ).pack(side="right")

        # ===== Filters =====
        filter_frame = ctk.CTkFrame(self)
        filter_frame.pack(fill="x", padx=20, pady=10)

        self.year_var = ctk.StringVar()
        self.exam_var = ctk.StringVar()
        self.class_var = ctk.StringVar()
        self.section_var = ctk.StringVar()
        self.student_var = ctk.StringVar()

        ctk.CTkLabel(filter_frame, text="Academic Year").grid(row=0, column=0)
        self.year_cb = ctk.CTkComboBox(
            filter_frame,
            variable=self.year_var,
            width=160,
            command=lambda _: self.load_exams()
        )
        self.year_cb.grid(row=1, column=0, padx=6)

        ctk.CTkLabel(filter_frame, text="Exam").grid(row=0, column=1)
        self.exam_cb = ctk.CTkComboBox(
            filter_frame,
            variable=self.exam_var,
            width=180
        )
        self.exam_cb.grid(row=1, column=1, padx=6)

        ctk.CTkLabel(filter_frame, text="Class").grid(row=0, column=2)
        self.class_cb = ctk.CTkComboBox(
            filter_frame,
            variable=self.class_var,
            width=120,
            command=lambda _: self.load_sections()
        )
        self.class_cb.grid(row=1, column=2, padx=6)

        ctk.CTkLabel(filter_frame, text="Section").grid(row=0, column=3)
        self.section_cb = ctk.CTkComboBox(
            filter_frame,
            variable=self.section_var,
            width=100,
            command=lambda _: self.load_students()
        )
        self.section_cb.grid(row=1, column=3, padx=6)

        ctk.CTkLabel(filter_frame, text="Student").grid(row=0, column=4)
        self.student_cb = ctk.CTkComboBox(
            filter_frame,
            variable=self.student_var,
            width=220
        )
        self.student_cb.grid(row=1, column=4, padx=6)

        # ===== Buttons =====
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=10)

        ctk.CTkButton(
            btn_frame,
            text="VIEW SINGLE EXAM",
            width=240,
            height=45,
            fg_color="#22c55e",
            command=self.generate_single_exam
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_frame,
            text="VIEW FULL REPORT",
            width=240,
            height=45,
            fg_color="#f59e0b",
            command=self.generate_full_report
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_frame,
            text="PRINT SINGLE EXAM PDF",
            width=260,
            height=45,
            fg_color="#0ea5e9",
            command=self.print_single_exam_pdf
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_frame,
            text="PRINT FULL REPORT CARD",
            width=280,
            height=45,
            fg_color="#9333ea",
            command=self.print_full_report_pdf
        ).pack(side="left", padx=6)

        # ===== Output =====
        self.output = ctk.CTkTextbox(
            self,
            width=900,
            height=420,
            font=("Consolas", 14)
        )
        self.output.pack(padx=20, pady=10)

    # ================= LOAD DATA =================
    def load_academic_years(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT year FROM academic_years ORDER BY year DESC")
        years = [r[0] for r in cur.fetchall()]
        con.close()

        self.year_cb.configure(values=years)
        if years:
            self.year_var.set(years[0])
            self.load_exams()

    def load_exams(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT e.name
            FROM exams e
            JOIN academic_years a ON e.academic_year_id = a.id
            WHERE a.year=?
        """, (self.year_var.get(),))
        exams = [r[0] for r in cur.fetchall()]
        con.close()

        self.exam_cb.configure(values=exams)
        if exams:
            self.exam_var.set(exams[0])

    def load_classes(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT DISTINCT class FROM students ORDER BY class")
        classes = [r[0] for r in cur.fetchall()]
        con.close()

        self.class_cb.configure(values=classes)
        if classes:
            self.class_var.set(classes[0])
            self.load_sections()

    def load_sections(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT DISTINCT section FROM students WHERE class=?", (self.class_var.get(),))
        sections = [r[0] for r in cur.fetchall()]
        con.close()

        self.section_cb.configure(values=sections)
        if sections:
            self.section_var.set(sections[0])
            self.load_students()

    def load_students(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT id, name FROM students
            WHERE class=? AND section=?
            ORDER BY name
        """, (self.class_var.get(), self.section_var.get()))
        rows = cur.fetchall()
        con.close()

        self.students_map = {name: sid for sid, name in rows}
        self.student_cb.configure(values=list(self.students_map.keys()))
        if rows:
            self.student_var.set(rows[0][1])

    # ================= VIEW =================
    def generate_single_exam(self):
        self.output.delete("1.0", "end")
        if not self.student_var.get() or not self.exam_var.get():
            messagebox.showwarning("Missing", "Select student & exam")
            return

        student_id = self.students_map[self.student_var.get()]
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT id FROM exams WHERE name=?", (self.exam_var.get(),))
        exam_id = cur.fetchone()[0]

        cur.execute("""
            SELECT subject, marks FROM marks
            WHERE student_id=? AND exam_id=?
        """, (student_id, exam_id))
        rows = cur.fetchall()
        con.close()

        self._print_exam_block(self.exam_var.get(), rows)

    def generate_full_report(self):
        self.output.delete("1.0", "end")
        if not self.student_var.get():
            return
        student_id = self.students_map[self.student_var.get()]

        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT e.name, m.subject, m.marks
            FROM marks m JOIN exams e ON m.exam_id=e.id
            WHERE m.student_id=?
        """, (student_id,))
        rows = cur.fetchall()
        con.close()

        exam_map = {}
        for e, s, m in rows:
            exam_map.setdefault(e, []).append((s, m))

        for e, data in exam_map.items():
            self._print_exam_block(e, data)

    # ================= PRINT PDF =================
    def print_single_exam_pdf(self):
        if not self.student_var.get() or not self.exam_var.get():
            messagebox.showwarning("Missing", "Select student & exam")
            return

        student_id = self.students_map[self.student_var.get()]
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT id FROM exams WHERE name=?", (self.exam_var.get(),))
        exam_id = cur.fetchone()[0]
        con.close()

        generate_single_exam_report(student_id, exam_id)

    def print_full_report_pdf(self):
        if not self.student_var.get():
            messagebox.showwarning("Missing", "Select student")
            return

        student_id = self.students_map[self.student_var.get()]
        generate_full_report_card(student_id)

    # ================= HELPER =================
    def _print_exam_block(self, exam, rows):
        total = sum(m for _, m in rows)
        percent = round((total / (len(rows) * 100)) * 100, 2) if rows else 0
        result = "PASS" if percent >= 33 else "FAIL"

        self.output.insert(
            "end",
            f"\nEXAM : {exam}\n"
            "-------------------------------------\n"
        )
        for s, m in rows:
            self.output.insert("end", f"{s:<25} {m}\n")

        self.output.insert(
            "end",
            f"TOTAL : {total} | % : {percent} | RESULT : {result}\n"
            "=====================================\n"
        )
