# exam_result.py
# FULLY COMPLETE – ADD RESULT + SEARCH & VIEW + PDF

import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3, os, tempfile, webbrowser

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

DB = "students.db"
STUDENT_TABLE = "students"


class ExamResultPage(ctk.CTkFrame):

    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f172a")
        self.pack(fill="both", expand=True)

        self.back_callback = back_callback
        self.selected_adm = None

        self.init_db()
        self.build_ui()

    # ================= DATABASE =================
    def conn(self):
        return sqlite3.connect(DB)

    def init_db(self):
        con = self.conn()
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS exam_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admission_no TEXT,
                class TEXT,
                section TEXT,
                exam TEXT,
                subject TEXT,
                marks REAL,
                total REAL,
                percentage REAL,
                result TEXT
            )
        """)
        con.commit()
        con.close()

    # ================= UI ROOT =================
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=10)

        if self.back_callback:
            ctk.CTkButton(header, text="← Back", command=self.back_callback).pack(side="left")

        ctk.CTkLabel(
            header,
            text="📘 EXAM & RESULT MANAGEMENT",
            font=("Arial", 26, "bold"),
            text_color="#facc15"
        ).pack(side="left", padx=20)

        self.mode = ctk.StringVar(value="add")

        mode_bar = ctk.CTkFrame(self, fg_color="#020617")
        mode_bar.pack(fill="x", padx=30, pady=10)

        ctk.CTkRadioButton(
            mode_bar, text="➕ Result Add",
            variable=self.mode, value="add",
            command=self.switch_mode
        ).pack(side="left", padx=20)

        ctk.CTkRadioButton(
            mode_bar, text="🔍 Search & View Result",
            variable=self.mode, value="search",
            command=self.switch_mode
        ).pack(side="left", padx=20)

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.build_add_ui()

    def clear_container(self):
        for w in self.container.winfo_children():
            w.destroy()

    def switch_mode(self):
        self.clear_container()
        if self.mode.get() == "add":
            self.build_add_ui()
        else:
            self.build_search_ui()

    # ================= ADD RESULT =================
    def build_add_ui(self):
        f = ctk.CTkFrame(self.container, fg_color="#111827", corner_radius=15)
        f.pack(fill="x", padx=30, pady=20)

        self.class_var = ctk.StringVar()
        self.section_var = ctk.StringVar()
        self.student_var = ctk.StringVar()
        self.exam_add_var = ctk.StringVar()
        self.subject_var = ctk.StringVar()
        self.marks_var = ctk.StringVar()
        self.total_var = ctk.StringVar(value="100")

        classes = ["Nursery", "LKG", "UKG"] + [str(i) for i in range(1, 13)]
        sections = ["A", "B", "C", "D"]

        cmb_class = ctk.CTkOptionMenu(f, values=classes, variable=self.class_var)
        cmb_section = ctk.CTkOptionMenu(f, values=sections, variable=self.section_var)
        cmb_student = ctk.CTkOptionMenu(f, values=[], variable=self.student_var)
        cmb_subject = ctk.CTkOptionMenu(
            f,
            values=["Hindi", "English", "Maths", "Science", "Biology", "Physics", "Chemistry"],
            variable=self.subject_var
        )

        fields = [
            ("Class", cmb_class),
            ("Section", cmb_section),
            ("Student", cmb_student),
            ("Exam", ctk.CTkEntry(f, textvariable=self.exam_add_var)),
            ("Subject", cmb_subject),
            ("Marks", ctk.CTkEntry(f, textvariable=self.marks_var)),
            ("Total", ctk.CTkEntry(f, textvariable=self.total_var)),
        ]

        for i, (lbl, widget) in enumerate(fields):
            ctk.CTkLabel(f, text=lbl).grid(row=i // 3, column=(i % 3) * 2, padx=10, pady=10)
            widget.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=10, pady=10)

        self.class_var.trace_add("write", self.load_students_add)
        self.section_var.trace_add("write", self.load_students_add)

        ctk.CTkButton(
            f, text="💾 Save Result",
            fg_color="#22c55e",
            command=self.save_result
        ).grid(row=3, column=0, columnspan=6, pady=15)

        # ---------- ADDED RESULT TABLE ----------
        table_frame = ctk.CTkFrame(self.container, fg_color="#020617")
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)

        self.add_tree = ttk.Treeview(
            table_frame,
            columns=("exam", "sub", "m", "t", "p", "r"),
            show="headings",
            height=8
        )

        for col, txt, w in [
            ("exam", "Exam", 120),
            ("sub", "Subject", 120),
            ("m", "Marks", 80),
            ("t", "Total", 80),
            ("p", "%", 80),
            ("r", "Result", 100),
        ]:
            self.add_tree.heading(col, text=txt)
            self.add_tree.column(col, width=w, anchor="center")

        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.add_tree.yview)
        self.add_tree.configure(yscrollcommand=sb.set)

        self.add_tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def load_students_add(self, *_):
        if not self.class_var.get() or not self.section_var.get():
            return

        con = self.conn()
        cur = con.cursor()
        cur.execute(f"""
            SELECT admission_no, name
            FROM {STUDENT_TABLE}
            WHERE class=? AND section=?
        """, (self.class_var.get(), self.section_var.get()))

        data = [f"{a} - {n}" for a, n in cur.fetchall()]
        con.close()

        if data:
            self.student_var.set(data[0])
            for w in self.container.winfo_children():
                if isinstance(w, ctk.CTkFrame):
                    for c in w.winfo_children():
                        if isinstance(c, ctk.CTkOptionMenu):
                            c.configure(values=data)

    def save_result(self):
        if not self.student_var.get() or not self.exam_add_var.get():
            messagebox.showerror("Error", "Student & Exam required")
            return

        adm = self.student_var.get().split(" - ")[0]

        try:
            marks = float(self.marks_var.get())
            total = float(self.total_var.get())
        except:
            messagebox.showerror("Error", "Marks must be numeric")
            return

        percent = round((marks / total) * 100, 2)
        res = "PASS" if percent >= 33 else "FAIL"

        con = self.conn()
        cur = con.cursor()
        cur.execute("""
            INSERT INTO exam_results
            (admission_no, class, section, exam, subject, marks, total, percentage, result)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            adm,
            self.class_var.get(),
            self.section_var.get(),
            self.exam_add_var.get(),
            self.subject_var.get(),
            marks, total, percent, res
        ))
        con.commit()
        con.close()

        self.add_tree.insert("", "end", values=(
            self.exam_add_var.get(),
            self.subject_var.get(),
            marks, total, percent, res
        ))

        messagebox.showinfo("Saved", "Result saved successfully")

    # ================= SEARCH & VIEW =================
    def build_search_ui(self):
        top = ctk.CTkFrame(self.container, fg_color="#020617")
        top.pack(fill="x", padx=30, pady=10)

        self.s_class = ctk.StringVar()
        self.s_section = ctk.StringVar()
        self.exam_var = ctk.StringVar()

        classes = ["Nursery", "LKG", "UKG"] + [str(i) for i in range(1, 13)]

        ctk.CTkOptionMenu(top, values=classes, variable=self.s_class).pack(side="left", padx=8)
        ctk.CTkOptionMenu(top, values=["A", "B", "C", "D"], variable=self.s_section).pack(side="left", padx=8)

        ctk.CTkButton(top, text="Load Students", command=self.load_students_search).pack(side="left", padx=8)

        self.exam_menu = ctk.CTkOptionMenu(top, values=[], variable=self.exam_var)
        self.exam_menu.pack(side="left", padx=8)

        ctk.CTkButton(top, text="View Result", command=self.load_exam_result).pack(side="left", padx=8)

        frame1 = ctk.CTkFrame(self.container)
        frame1.pack(fill="both", expand=True, padx=30, pady=10)

        self.student_tree = ttk.Treeview(frame1, columns=("adm", "name"), show="headings")
        for c, h in zip(("adm", "name"), ("Admission No", "Name")):
            self.student_tree.heading(c, text=h)
            self.student_tree.column(c, width=200)

        sb1 = ttk.Scrollbar(frame1, orient="vertical", command=self.student_tree.yview)
        self.student_tree.configure(yscrollcommand=sb1.set)

        self.student_tree.pack(side="left", fill="both", expand=True)
        sb1.pack(side="right", fill="y")

        self.student_tree.bind("<<TreeviewSelect>>", self.on_student_select)

        frame2 = ctk.CTkFrame(self.container)
        frame2.pack(fill="both", expand=True, padx=30, pady=10)

        self.result_tree = ttk.Treeview(
            frame2, columns=("sub", "m", "t", "p", "r"), show="headings"
        )

        for c, h in zip(("sub", "m", "t", "p", "r"),
                        ("Subject", "Marks", "Total", "%", "Result")):
            self.result_tree.heading(c, text=h)
            self.result_tree.column(c, width=120)

        sb2 = ttk.Scrollbar(frame2, orient="vertical", command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=sb2.set)

        self.result_tree.pack(side="left", fill="both", expand=True)
        sb2.pack(side="right", fill="y")

        btn = ctk.CTkFrame(self.container)
        btn.pack(pady=10)

        ctk.CTkButton(btn, text="🧾 Marksheet PDF", command=self.print_marksheet).pack(side="left", padx=10)
        ctk.CTkButton(btn, text="📘 Full Report Card", command=self.print_full_report).pack(side="left", padx=10)

    def load_students_search(self):
        self.student_tree.delete(*self.student_tree.get_children())

        con = self.conn()
        cur = con.cursor()
        cur.execute(f"""
            SELECT admission_no, name
            FROM {STUDENT_TABLE}
            WHERE class=? AND section=?
        """, (self.s_class.get(), self.s_section.get()))

        for r in cur.fetchall():
            self.student_tree.insert("", "end", values=r)
        con.close()

    def on_student_select(self, _):
        sel = self.student_tree.focus()
        if not sel:
            return

        self.selected_adm = self.student_tree.item(sel)["values"][0]

        con = self.conn()
        cur = con.cursor()
        cur.execute("SELECT DISTINCT exam FROM exam_results WHERE admission_no=?", (self.selected_adm,))
        exams = [r[0] for r in cur.fetchall()]
        con.close()

        if exams:
            self.exam_menu.configure(values=exams)
            self.exam_var.set(exams[0])

    def load_exam_result(self):
        self.result_tree.delete(*self.result_tree.get_children())

        if not self.selected_adm or not self.exam_var.get():
            return

        con = self.conn()
        cur = con.cursor()
        cur.execute("""
            SELECT subject, marks, total, percentage, result
            FROM exam_results
            WHERE admission_no=? AND exam=?
        """, (self.selected_adm, self.exam_var.get()))

        for r in cur.fetchall():
            self.result_tree.insert("", "end", values=r)
        con.close()

    # ================= PDF =================
    def print_marksheet(self):
        rows = [self.result_tree.item(i)["values"] for i in self.result_tree.get_children()]
        if not rows:
            return

        path = os.path.join(tempfile.gettempdir(), f"Marksheet_{self.selected_adm}.pdf")
        doc = SimpleDocTemplate(path, pagesize=A4)
        styles = getSampleStyleSheet()

        table = Table([["Subject", "Marks", "Total", "%", "Result"]] + rows)
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ]))

        doc.build([Paragraph("<b>MARKSHEET</b>", styles["Title"]), Spacer(1, 12), table])
        webbrowser.open(path)

    def print_full_report(self):
        con = self.conn()
        cur = con.cursor()
        cur.execute("""
            SELECT exam, subject, marks, total, percentage, result
            FROM exam_results
            WHERE admission_no=?
            ORDER BY exam
        """, (self.selected_adm,))
        rows = cur.fetchall()
        con.close()

        if not rows:
            return

        path = os.path.join(tempfile.gettempdir(), f"ReportCard_{self.selected_adm}.pdf")
        doc = SimpleDocTemplate(path, pagesize=A4)
        styles = getSampleStyleSheet()

        table = Table([["Exam", "Subject", "Marks", "Total", "%", "Result"]] + rows)
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ]))

        doc.build([Paragraph("<b>FULL REPORT CARD</b>", styles["Title"]), Spacer(1, 12), table])
        webbrowser.open(path)
