# timetable_edit.py
# Edit / Delete Period Wise Time Table

import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3

DB = "students.db"


class EditTimeTable(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.pack(fill="both", expand=True)

        self.selected_id = None

        self.build_ui()
        self.load_data()

    # ================= DB =================
    def get_conn(self):
        return sqlite3.connect(DB)

    # ================= UI =================
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)

        if self.back_callback:
            ctk.CTkButton(
                header, text="← Back", width=120,
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="✏️ EDIT TIME TABLE",
            font=("Arial", 28, "bold"),
            text_color="#facc15"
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
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        periods = [f"Period {i}" for i in range(1, 9)]

        self.class_dd = ctk.CTkOptionMenu(form, variable=self.class_var, values=classes)
        self.section_dd = ctk.CTkOptionMenu(form, variable=self.section_var, values=sections)
        self.day_dd = ctk.CTkOptionMenu(form, variable=self.day_var, values=days)
        self.period_dd = ctk.CTkOptionMenu(form, variable=self.period_var, values=periods)

        self.subject_entry = ctk.CTkEntry(form, textvariable=self.subject_var)
        self.teacher_entry = ctk.CTkEntry(form, textvariable=self.teacher_var)

        widgets = [
            ("Class", self.class_dd),
            ("Section", self.section_dd),
            ("Day", self.day_dd),
            ("Period", self.period_dd),
            ("Subject", self.subject_entry),
            ("Teacher", self.teacher_entry),
        ]

        for i, (lbl, w) in enumerate(widgets):
            ctk.CTkLabel(form, text=lbl, font=("Arial", 14, "bold")).grid(
                row=i // 3, column=(i % 3) * 2, padx=10, pady=10, sticky="e"
            )
            w.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=10, pady=10)

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.grid(row=2, column=0, columnspan=6, pady=15)

        ctk.CTkButton(
            btns, text="💾 Update",
            fg_color="#22c55e",
            width=160,
            command=self.update_row
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btns, text="🗑 Delete",
            fg_color="#ef4444",
            width=160,
            command=self.delete_row
        ).pack(side="left", padx=10)

        # ---------- TABLE ----------
        table_frame = ctk.CTkFrame(self, fg_color="#020617")
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)

        cols = ("ID", "Class", "Section", "Day", "Period", "Subject", "Teacher")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")

        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)

        self.tree.column("ID", width=60)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    # ================= DATA =================
    def load_data(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, class, section, day, period, subject, teacher
            FROM timetable
        """)
        for row in cur.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def on_select(self, event):
        item = self.tree.focus()
        if not item:
            return

        row = self.tree.item(item)["values"]
        self.selected_id = row[0]

        self.class_var.set(row[1])
        self.section_var.set(row[2])
        self.day_var.set(row[3])
        self.period_var.set(row[4])
        self.subject_var.set(row[5])
        self.teacher_var.set(row[6])

    # ================= ACTIONS =================
    def update_row(self):
        if not self.selected_id:
            messagebox.showwarning("Select", "Please select a row to update")
            return

        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("""
            UPDATE timetable SET
                class=?,
                section=?,
                day=?,
                period=?,
                subject=?,
                teacher=?
            WHERE id=?
        """, (
            self.class_var.get(),
            self.section_var.get(),
            self.day_var.get(),
            self.period_var.get(),
            self.subject_var.get(),
            self.teacher_var.get(),
            self.selected_id
        ))
        conn.commit()
        conn.close()

        self.load_data()
        messagebox.showinfo("Updated", "Time table updated successfully")

    def delete_row(self):
        if not self.selected_id:
            messagebox.showwarning("Select", "Please select a row to delete")
            return

        if not messagebox.askyesno("Confirm", "Delete selected period?"):
            return

        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM timetable WHERE id=?", (self.selected_id,))
        conn.commit()
        conn.close()

        self.selected_id = None
        self.load_data()
        messagebox.showinfo("Deleted", "Time table entry deleted")
