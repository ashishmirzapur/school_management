import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox

DB_NAME = "students.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


# ================== DATABASE INIT ==================
def init_db():
    con = get_connection()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            exam_id INTEGER,
            subject TEXT,
            marks INTEGER,
            total INTEGER,
            grade TEXT,
            UNIQUE(student_id, exam_id, subject)
        )
    """)

    con.commit()
    con.close()


# ================== MARKS ENTRY PAGE ==================
class MarksEntryPage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f172a")
        init_db()

        self.back_callback = back_callback
        self.selected_student = None
        self.exams = {}
        self.subject_entries = {}

        self.pack(fill="both", expand=True)
        self.build_ui()
        self.load_academic_years()
        self.load_classes()

    # ---------------- UI ----------------
    def build_ui(self):
        ctk.CTkLabel(
            self, text="MARKS ENTRY",
            font=("Montserrat", 24, "bold")
        ).pack(pady=15)

        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=15)

        self.academic_var = ctk.StringVar()
        self.class_var = ctk.StringVar()
        self.section_var = ctk.StringVar()
        self.exam_var = ctk.StringVar()

        # Academic Year
        ctk.CTkLabel(top, text="Academic Year").grid(row=0, column=0)
        self.academic_cb = ttk.Combobox(
            top, textvariable=self.academic_var,
            state="readonly", width=18
        )
        self.academic_cb.grid(row=1, column=0, padx=6)
        self.academic_cb.bind("<<ComboboxSelected>>", self.load_exams)

        # Class
        ctk.CTkLabel(top, text="Class").grid(row=0, column=1)
        self.class_cb = ttk.Combobox(
            top, textvariable=self.class_var,
            state="readonly", width=12
        )
        self.class_cb.grid(row=1, column=1, padx=6)
        self.class_cb.bind("<<ComboboxSelected>>", self.load_sections)

        # Section
        ctk.CTkLabel(top, text="Section").grid(row=0, column=2)
        self.section_cb = ttk.Combobox(
            top, textvariable=self.section_var,
            state="readonly", width=10
        )
        self.section_cb.grid(row=1, column=2, padx=6)

        ctk.CTkButton(
            top, text="Load Students",
            command=self.load_students
        ).grid(row=1, column=3, padx=12)

        # ---------------- Students Table ----------------
        self.tree = ttk.Treeview(
            self,
            columns=("id", "adm", "name", "class", "sec"),
            show="headings",
            height=8
        )
        for c in self.tree["columns"]:
            self.tree.heading(c, text=c.upper())
            self.tree.column(c, width=140, anchor="center")

        self.tree.pack(fill="x", padx=15, pady=12)
        self.tree.bind("<Double-1>", self.student_double_click)

        # ---------------- Exam ----------------
        exam_frame = ctk.CTkFrame(self)
        exam_frame.pack(fill="x", padx=15)

        ctk.CTkLabel(exam_frame, text="Select Exam").pack(side="left", padx=6)
        self.exam_cb = ttk.Combobox(
            exam_frame, textvariable=self.exam_var,
            state="readonly", width=30
        )
        self.exam_cb.pack(side="left")
        self.exam_cb.bind("<<ComboboxSelected>>", self.load_subjects)

        # ---------------- Marks Area ----------------
        self.marks_frame = ctk.CTkFrame(self)
        self.marks_frame.pack(fill="both", expand=True, padx=15, pady=15)

    # ---------------- Load Masters ----------------
    def load_academic_years(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT year FROM academic_years ORDER BY year DESC")
        self.academic_cb["values"] = [r[0] for r in cur.fetchall()]
        con.close()

    def load_classes(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT DISTINCT class FROM students ORDER BY class")
        self.class_cb["values"] = [r[0] for r in cur.fetchall()]
        con.close()

    def load_sections(self, e=None):
        con = get_connection()
        cur = con.cursor()
        cur.execute(
            "SELECT DISTINCT section FROM students WHERE class=?",
            (self.class_var.get(),)
        )
        self.section_cb["values"] = [r[0] for r in cur.fetchall()]
        con.close()

    # ---------------- Students ----------------
    def load_students(self):
        if not self.class_var.get() or not self.section_var.get():
            messagebox.showwarning("Required", "Select Class & Section")
            return

        self.tree.delete(*self.tree.get_children())
        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT id, admission_no, name, class, section
            FROM students
            WHERE class=? AND section=?
            ORDER BY name
        """, (self.class_var.get(), self.section_var.get()))

        for r in cur.fetchall():
            self.tree.insert("", "end", values=r)
        con.close()

    def student_double_click(self, e):
        item = self.tree.focus()
        if not item:
            return

        self.selected_student = self.tree.item(item)["values"][0]
        self.load_exams()

    # ---------------- Exams ----------------
    def load_exams(self, e=None):
        if not self.academic_var.get():
            return

        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT e.id, e.name
            FROM exams e
            JOIN academic_years a ON e.academic_year_id=a.id
            WHERE a.year=?
        """, (self.academic_var.get(),))

        rows = cur.fetchall()
        self.exams = {name: eid for eid, name in rows}
        self.exam_cb["values"] = list(self.exams.keys())

        if rows:
            self.exam_cb.current(0)
            self.load_subjects()

        con.close()

    # ---------------- Subjects & Marks ----------------
    def load_subjects(self, e=None):
        for w in self.marks_frame.winfo_children():
            w.destroy()

        if not self.exam_var.get() or not self.selected_student:
            return

        exam_id = self.exams[self.exam_var.get()]
        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            SELECT subject, max_marks, min_marks
            FROM subjects
            WHERE academic_year_id=(
                SELECT id FROM academic_years WHERE year=?
            ) AND class=?
        """, (self.academic_var.get(), self.class_var.get()))

        subjects = cur.fetchall()
        if not subjects:
            messagebox.showwarning("No Subjects", "Subjects not defined")
            con.close()
            return

        cur.execute("""
            SELECT COUNT(*) FROM marks
            WHERE student_id=? AND exam_id=?
        """, (self.selected_student, exam_id))

        locked = cur.fetchone()[0] > 0

        self.subject_entries.clear()
        row = 0

        for sub, max_m, min_m in subjects:
            ctk.CTkLabel(
                self.marks_frame,
                text=f"{sub}  (Max {max_m} | Min {min_m})"
            ).grid(row=row, column=0, sticky="w", pady=4)

            var = ctk.StringVar()
            ent = ctk.CTkEntry(self.marks_frame, textvariable=var, width=80)
            ent.grid(row=row, column=1, padx=8)

            if locked:
                cur.execute("""
                    SELECT marks FROM marks
                    WHERE student_id=? AND exam_id=? AND subject=?
                """, (self.selected_student, exam_id, sub))
                r = cur.fetchone()
                if r:
                    var.set(r[0])
                ent.configure(state="disabled")

            self.subject_entries[sub] = (var, max_m)
            row += 1

        if not locked:
            ctk.CTkButton(
                self.marks_frame,
                text="Save Marks",
                command=lambda: self.save_marks(exam_id)
            ).grid(row=row, column=0, columnspan=2, pady=20)
        else:
            ctk.CTkLabel(
                self.marks_frame,
                text="🔒 Marks Locked (Already Saved)",
                text_color="red"
            ).grid(row=row, column=0, columnspan=2)

        con.close()

    # ---------------- Save ----------------
    def save_marks(self, exam_id):
        total = 0
        for sub, (var, max_m) in self.subject_entries.items():
            m = int(var.get() or 0)
            if m > max_m:
                messagebox.showerror("Invalid", f"{sub} exceeds max marks")
                return
            total += m

        grade = "A" if total >= 450 else "B" if total >= 350 else "C" if total >= 250 else "D"

        con = get_connection()
        cur = con.cursor()

        for sub, (var, _) in self.subject_entries.items():
            cur.execute("""
                INSERT INTO marks
                (student_id, exam_id, subject, marks, total, grade)
                VALUES (?,?,?,?,?,?)
            """, (
                self.selected_student,
                exam_id,
                sub,
                int(var.get() or 0),
                total,
                grade
            ))

        con.commit()
        con.close()
        messagebox.showinfo("Success", "Marks Saved & Locked")
        self.load_subjects()
