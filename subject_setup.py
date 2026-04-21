import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox

DB = "students.db"

THEME_BG = "#0b0f1a"
CARD_BG = "#111827"
ACCENT = "#22d3ee"
BTN_GREEN = "#22c55e"
BTN_RED = "#ef4444"


def get_connection():
    return sqlite3.connect(DB)


class SubjectSetupPage(ctk.CTkScrollableFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color=THEME_BG)
        self.back_callback = back_callback
        self.selected_subject_id = None

        self.init_db()
        self.build_ui()
        self.load_years()
        self.load_classes()
        self.load_subjects()

    # ================= DATABASE =================
    def init_db(self):
        con = get_connection()
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                academic_year_id INTEGER NOT NULL,
                class TEXT NOT NULL,
                subject TEXT NOT NULL,
                max_marks INTEGER NOT NULL,
                min_marks INTEGER NOT NULL,
                UNIQUE(academic_year_id, class, subject)
            )
        """)

        con.commit()
        con.close()

    # ================= UI =================
    def build_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=40)

        ctk.CTkLabel(
            header,
            text="SUBJECT SETUP",
            font=("Montserrat", 30, "bold"),
            text_color=ACCENT
        ).pack(side="left")

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="← Back",
                width=140,
                command=self.back_callback
            ).pack(side="right")

        card = ctk.CTkFrame(
            self,
            fg_color=CARD_BG,
            corner_radius=20,
            border_width=2,
            border_color=ACCENT
        )
        card.pack(padx=70, pady=25, fill="x")

        ctk.CTkLabel(
            card,
            text="Add / Edit Subject",
            font=("Montserrat", 22, "bold"),
            text_color=ACCENT
        ).pack(pady=15)

        # Academic Year
        self.year_var = ctk.StringVar()
        self.year_cb = ctk.CTkComboBox(card, width=300, variable=self.year_var)
        self.year_cb.pack(pady=6)

        # Class
        self.class_var = ctk.StringVar()
        self.class_cb = ctk.CTkComboBox(card, width=300, variable=self.class_var)
        self.class_cb.pack(pady=6)

        # Subject
        self.subject_entry = ctk.CTkEntry(
            card,
            width=300,
            placeholder_text="Subject Name"
        )
        self.subject_entry.pack(pady=6)

        # Max / Min
        mm_frame = ctk.CTkFrame(card, fg_color="transparent")
        mm_frame.pack(pady=6)

        self.max_entry = ctk.CTkEntry(mm_frame, width=140, placeholder_text="Max Marks")
        self.max_entry.pack(side="left", padx=5)

        self.min_entry = ctk.CTkEntry(mm_frame, width=140, placeholder_text="Min Marks")
        self.min_entry.pack(side="left", padx=5)

        # Buttons
        btn = ctk.CTkFrame(card, fg_color="transparent")
        btn.pack(pady=12)

        ctk.CTkButton(btn, text="Save", fg_color=BTN_GREEN,
                      command=self.save_subject).pack(side="left", padx=8)
        ctk.CTkButton(btn, text="Delete", fg_color=BTN_RED,
                      command=self.delete_subject).pack(side="left", padx=8)

        # List
        self.tree = ttk.Treeview(
            self,
            columns=("id", "year", "class", "subject", "max", "min"),
            show="headings",
            height=10
        )

        for c in self.tree["columns"][1:]:
            self.tree.heading(c, text=c.upper())

        self.tree.column("id", width=0, stretch=False)
        self.tree.pack(fill="both", expand=True, padx=60, pady=20)
        self.tree.bind("<Double-1>", self.on_select)

    # ================= LOGIC =================
    def load_years(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT year FROM academic_years ORDER BY year DESC")
        years = [r[0] for r in cur.fetchall()]
        con.close()
        self.year_cb.configure(values=years)
        if years:
            self.year_var.set(years[0])

    def load_classes(self):
        con = get_connection()
        cur = con.cursor()
        cur.execute("SELECT DISTINCT class FROM students ORDER BY class")
        classes = [r[0] for r in cur.fetchall()]
        con.close()
        self.class_cb.configure(values=classes)
        if classes:
            self.class_var.set(classes[0])

    def save_subject(self):
        if not all([
            self.year_var.get(),
            self.class_var.get(),
            self.subject_entry.get(),
            self.max_entry.get(),
            self.min_entry.get()
        ]):
            messagebox.showwarning("Required", "All fields required")
            return

        con = get_connection()
        cur = con.cursor()

        cur.execute(
            "SELECT id FROM academic_years WHERE year=?",
            (self.year_var.get(),)
        )
        year_id = cur.fetchone()[0]

        try:
            cur.execute("""
                INSERT OR REPLACE INTO subjects
                (academic_year_id, class, subject, max_marks, min_marks)
                VALUES (?,?,?,?,?)
            """, (
                year_id,
                self.class_var.get(),
                self.subject_entry.get(),
                int(self.max_entry.get()),
                int(self.min_entry.get())
            ))
            con.commit()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate", "Subject already exists")

        con.close()
        self.load_subjects()

    def load_subjects(self):
        self.tree.delete(*self.tree.get_children())

        con = get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT s.id, a.year, s.class, s.subject, s.max_marks, s.min_marks
            FROM subjects s
            JOIN academic_years a ON s.academic_year_id=a.id
            ORDER BY a.year, s.class
        """)

        for r in cur.fetchall():
            self.tree.insert("", "end", values=r)

        con.close()

    def on_select(self, e):
        d = self.tree.item(self.tree.focus())["values"]
        if not d:
            return
        self.selected_subject_id = d[0]
        self.year_var.set(d[1])
        self.class_var.set(d[2])
        self.subject_entry.delete(0, "end")
        self.subject_entry.insert(0, d[3])
        self.max_entry.delete(0, "end")
        self.max_entry.insert(0, d[4])
        self.min_entry.delete(0, "end")
        self.min_entry.insert(0, d[5])

    def delete_subject(self):
        if not self.selected_subject_id:
            return
        con = get_connection()
        cur = con.cursor()
        cur.execute("DELETE FROM subjects WHERE id=?", (self.selected_subject_id,))
        con.commit()
        con.close()
        self.load_subjects()
