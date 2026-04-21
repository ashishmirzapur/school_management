import customtkinter as ctk
import sqlite3
from tkinter import messagebox, ttk

DB = "students.db"

THEME_BG = "#0b0f1a"
CARD_BG = "#111827"
ACCENT = "#22d3ee"
BTN_GREEN = "#22c55e"
BTN_RED = "#ef4444"
TEXT_MUTED = "#9ca3af"


class ExamSetupPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color=THEME_BG)
        self.back_callback = back_callback
        self.selected_exam_id = None
        self.init_db()
        self.build_ui()
        self.load_years()
        self.load_exams()

    # ================= DATABASE =================
    def init_db(self):
        con = sqlite3.connect(DB)
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS academic_years (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year TEXT UNIQUE NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                academic_year_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                FOREIGN KEY (academic_year_id) REFERENCES academic_years(id)
            )
        """)

        con.commit()
        con.close()

    # ================= UI =================
    def build_ui(self):

        # ---------- HEADER ----------
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=40)

        ctk.CTkLabel(
            header,
            text="EXAM MANAGEMENT",
            font=("Montserrat", 30, "bold"),
            text_color=ACCENT
        ).pack(side="left")

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="← Back",
                width=140,
                height=36,
                command=self.back_callback
            ).pack(side="right")

        # ---------- CARD ----------
        card = ctk.CTkFrame(
            self,
            fg_color=CARD_BG,
            corner_radius=20,
            border_width=2,
            border_color=ACCENT
        )
        card.pack(pady=25, padx=70, fill="x")

        ctk.CTkLabel(
            card,
            text="Create / Edit Exam",
            font=("Montserrat", 22, "bold"),
            text_color=ACCENT
        ).pack(pady=(20, 15))

        # Academic Year Entry
        self.year_entry = ctk.CTkEntry(
            card,
            width=340,
            height=42,
            placeholder_text="Academic Year (2024-25)"
        )
        self.year_entry.pack(pady=6)

        ctk.CTkButton(
            card,
            text="Add Academic Year",
            width=220,
            height=36,
            command=self.save_year
        ).pack(pady=8)

        # Year Dropdown
        self.year_combo = ctk.CTkComboBox(
            card,
            width=340,
            height=40,
            values=[]
        )
        self.year_combo.pack(pady=8)

        # Exam Name Entry
        self.exam_entry = ctk.CTkEntry(
            card,
            width=340,
            height=42,
            placeholder_text="Exam Name (PT-1, Half Yearly, Annual)",
            justify="center"
        )
        self.exam_entry.pack(pady=(10, 4))

        # Exam Preview
        self.exam_preview = ctk.CTkLabel(
            card,
            text="",
            font=("Montserrat", 13, "italic"),
            text_color=TEXT_MUTED,
            anchor="center"
        )
        self.exam_preview.pack(pady=(0, 12))

        # Buttons
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(pady=12)

        ctk.CTkButton(
            btn_frame,
            text="Save / Update",
            fg_color=BTN_GREEN,
            width=160,
            height=38,
            command=self.save_exam
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            btn_frame,
            text="Delete",
            fg_color=BTN_RED,
            width=140,
            height=38,
            command=self.delete_exam
        ).pack(side="left", padx=8)

        # ---------- LIST ----------
        list_frame = ctk.CTkFrame(
            self,
            fg_color=CARD_BG,
            corner_radius=18,
            border_width=2,
            border_color=ACCENT
        )
        list_frame.pack(padx=60, pady=25, fill="both", expand=True)

        ctk.CTkLabel(
            list_frame,
            text="Exam List (Double Click to Edit)",
            font=("Montserrat", 20, "bold"),
            text_color=ACCENT
        ).pack(pady=10)

        self.tree = ttk.Treeview(
            list_frame,
            columns=("id", "year", "exam"),
            show="headings",
            height=7
        )

        self.tree.heading("year", text="Academic Year")
        self.tree.heading("exam", text="Exam Name")

        self.tree.column("id", width=0, stretch=False)
        self.tree.column("year", width=180, anchor="center")
        self.tree.column("exam", width=300, anchor="center")

        self.tree.pack(padx=25, pady=10, fill="x")
        self.tree.bind("<Double-1>", self.on_select_exam)

    # ================= LOGIC =================
    def save_year(self):
        year = self.year_entry.get().strip()
        if not year:
            messagebox.showwarning("Required", "Academic year required")
            return

        try:
            con = sqlite3.connect(DB)
            cur = con.cursor()
            cur.execute("INSERT INTO academic_years (year) VALUES (?)", (year,))
            con.commit()
            con.close()
            self.year_entry.delete(0, "end")
            self.load_years()
        except sqlite3.IntegrityError:
            messagebox.showwarning("Exists", "Academic year already exists")

    def load_years(self):
        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("SELECT year FROM academic_years ORDER BY year DESC")
        years = [r[0] for r in cur.fetchall()]
        con.close()

        self.year_combo.configure(values=years)
        if years:
            self.year_combo.set(years[0])

    def save_exam(self):
        year = self.year_combo.get()
        exam = self.exam_entry.get().strip()

        if not year or not exam:
            messagebox.showwarning("Required", "Select year and enter exam name")
            return

        con = sqlite3.connect(DB)
        cur = con.cursor()

        cur.execute("SELECT id FROM academic_years WHERE year=?", (year,))
        row = cur.fetchone()
        if not row:
            con.close()
            return

        year_id = row[0]

        if self.selected_exam_id:
            cur.execute(
                "UPDATE exams SET academic_year_id=?, name=? WHERE id=?",
                (year_id, exam, self.selected_exam_id)
            )
        else:
            cur.execute(
                "INSERT INTO exams (academic_year_id, name) VALUES (?,?)",
                (year_id, exam)
            )

        con.commit()
        con.close()

        self.selected_exam_id = None
        self.exam_entry.delete(0, "end")
        self.exam_preview.configure(text="")
        self.load_exams()

    def delete_exam(self):
        item = self.tree.focus()
        if not item:
            return

        exam_id = self.tree.item(item)["values"][0]

        if not messagebox.askyesno("Confirm", "Delete selected exam?"):
            return

        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("DELETE FROM exams WHERE id=?", (exam_id,))
        con.commit()
        con.close()

        self.selected_exam_id = None
        self.exam_entry.delete(0, "end")
        self.exam_preview.configure(text="")
        self.load_exams()

    def on_select_exam(self, event):
        item = self.tree.focus()
        data = self.tree.item(item)["values"]
        if not data:
            return

        self.selected_exam_id = data[0]
        self.year_combo.set(data[1])

        self.exam_entry.delete(0, "end")
        self.exam_entry.insert(0, data[2])

        self.exam_preview.configure(text=f"Selected Exam : {data[2]}")

    def load_exams(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        con = sqlite3.connect(DB)
        cur = con.cursor()
        cur.execute("""
            SELECT exams.id, academic_years.year, exams.name
            FROM exams
            JOIN academic_years
            ON exams.academic_year_id = academic_years.id
            ORDER BY academic_years.year DESC
        """)
        rows = cur.fetchall()
        con.close()

        for row in rows:
            self.tree.insert("", "end", values=row)
