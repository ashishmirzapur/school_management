import customtkinter as ctk
import sqlite3
from tkinter import messagebox
import tempfile, os, sys

DB = "students.db"


def get_connection():
    return sqlite3.connect(DB, timeout=10)


class ResultProcessingPage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f172a")
        self.back_callback = back_callback

        self.init_db()
        self.build_ui()

        self.load_academic_years()
        self.load_classes()

    # ================= DATABASE =================
    def init_db(self):
        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                exam_id INTEGER,
                total INTEGER,
                percentage REAL,
                result TEXT,
                UNIQUE(student_id, exam_id)
            )
        """)

        con.commit()
        con.close()

    # ================= UI =================
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=15)

        if self.back_callback:
            ctk.CTkButton(
                header, text="← Back",
                width=120,
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="RESULT PROCESSING",
            font=("Montserrat", 30, "bold"),
            text_color="#22d3ee"
        ).pack(side="left", padx=20)

        filter_frame = ctk.CTkFrame(self)
        filter_frame.pack(padx=20, pady=10, fill="x")

        self.year_var = ctk.StringVar()
        self.exam_var = ctk.StringVar()
        self.class_var = ctk.StringVar()
        self.section_var = ctk.StringVar()

        ctk.CTkLabel(filter_frame, text="Academic Year").grid(row=0, column=0)
        self.year_cb = ctk.CTkComboBox(
            filter_frame,
            variable=self.year_var,
            width=160,
            command=lambda _: self.load_exams()
        )
        self.year_cb.grid(row=1, column=0, padx=6)

        ctk.CTkLabel(filter_frame, text="Exam").grid(row=0, column=1)
        self.exam_cb = ctk.CTkComboBox(filter_frame, variable=self.exam_var, width=180)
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
        self.section_cb = ctk.CTkComboBox(filter_frame, variable=self.section_var, width=100)
        self.section_cb.grid(row=1, column=3, padx=6)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=15)

        ctk.CTkButton(
            btn_frame, text="PROCESS RESULT",
            width=240, height=48,
            fg_color="#22c55e",
            command=self.process_result
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_frame, text="VIEW SUMMARY",
            width=240, height=48,
            fg_color="#38bdf8",
            command=self.show_summary
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_frame, text="🖨 PRINT",
            width=200, height=48,
            fg_color="#f59e0b",
            command=self.print_result
        ).pack(side="left", padx=6)

        self.output = ctk.CTkTextbox(self, width=900, height=360, font=("Consolas", 14))
        self.output.pack(padx=20, pady=15)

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
            SELECT e.name FROM exams e
            JOIN academic_years a ON e.academic_year_id=a.id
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
        cur.execute(
            "SELECT DISTINCT section FROM students WHERE class=?",
            (self.class_var.get(),)
        )
        sections = [r[0] for r in cur.fetchall()]
        con.close()

        self.section_cb.configure(values=sections)
        if sections:
            self.section_var.set(sections[0])

    # ================= RESULT =================
    def process_result(self):
        con = get_connection()
        cur = con.cursor()

        cur.execute("SELECT id FROM exams WHERE name=?", (self.exam_var.get(),))
        exam_id = cur.fetchone()[0]

        cur.execute("""
            SELECT m.student_id, SUM(m.marks), COUNT(m.subject)
            FROM marks m
            JOIN students s ON m.student_id=s.id
            WHERE m.exam_id=? AND s.class=? AND s.section=?
            GROUP BY m.student_id
        """, (exam_id, self.class_var.get(), self.section_var.get()))

        for sid, total, cnt in cur.fetchall():
            percent = round((total / (cnt * 100)) * 100, 2)
            result = "PASS" if percent >= 33 else "FAIL"

            cur.execute("""
                INSERT OR REPLACE INTO results
                (student_id, exam_id, total, percentage, result)
                VALUES (?, ?, ?, ?, ?)
            """, (sid, exam_id, total, percent, result))

        con.commit()
        con.close()
        messagebox.showinfo("Success", "Result processed successfully")

    def show_summary(self):
        self.output.delete("1.0", "end")

        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT s.name, e.name, r.total, r.percentage, r.result
            FROM results r
            JOIN students s ON r.student_id=s.id
            JOIN exams e ON r.exam_id=e.id
            WHERE s.class=? AND s.section=?
            ORDER BY s.name
        """, (self.class_var.get(), self.section_var.get()))

        rows = cur.fetchall()
        con.close()

        self.output.insert(
            "end",
            "STUDENT NAME        EXAM        TOTAL   %AGE   RESULT\n"
            "-----------------------------------------------------------\n"
        )

        for n, ex, t, p, r in rows:
            self.output.insert("end", f"{n:<20} {ex:<10} {t:<7} {p:<6}% {r}\n")

    # ================= PRINT =================
    def print_result(self):
        text = self.output.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Empty", "Nothing to print")
            return

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8") as f:
            f.write(text)
            file_path = f.name

        if sys.platform.startswith("win"):
            os.startfile(file_path, "print")
        else:
            messagebox.showinfo("Print", "Print supported on Windows only")
