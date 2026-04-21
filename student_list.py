import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime


class StudentList(ctk.CTkFrame):
    def __init__(self, parent, open_profile_callback, open_edit_callback, back_callback=None):
        super().__init__(parent, fg_color="#0e0f15")

        self.open_profile_callback = open_profile_callback
        self.open_edit_callback = open_edit_callback
        self.back_callback = back_callback

        self.page = 1
        self.page_size = 50

        self.build_header()
        self.build_search()
        self.build_count()
        self.build_pagination()
        self.build_table()
        self.load_data()

    # ---------------- HEADER ----------------
    def build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=15)

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="← Back",
                fg_color="#2f3546",
                hover_color="#475065",
                command=self.back_callback
            ).pack(side="left", padx=10)

        ctk.CTkLabel(
            header,
            text="STUDENT LIST",
            text_color="#00e4ff",
            font=("Montserrat", 40, "bold")
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            header,
            text="Export PDF",
            fg_color="#27c557",
            hover_color="#1da745",
            command=self.print_pdf
        ).pack(side="right", padx=8)

    # ---------------- SEARCH BAR ----------------
    def build_search(self):
        sf = ctk.CTkFrame(self, fg_color="#1b1e2b", corner_radius=15)
        sf.pack(fill="x", padx=30, pady=10)

        self.s_name = ctk.CTkEntry(sf, width=200, placeholder_text="Search by Name")
        self.s_name.grid(row=0, column=0, padx=10, pady=10)

        self.s_mobile = ctk.CTkEntry(sf, width=150, placeholder_text="Mobile")
        self.s_mobile.grid(row=0, column=1, padx=10)

        classes = ["", "Nursery", "LKG", "UKG"] + [f"{i}th Class" for i in range(1, 13)]
        self.s_class = ctk.CTkComboBox(sf, values=classes, width=140)
        self.s_class.grid(row=0, column=2, padx=10)

        self.s_section = ctk.CTkComboBox(sf, values=["", "A", "B", "C", "D", "E"], width=100)
        self.s_section.grid(row=0, column=3, padx=10)

        # 🔥 NEW — STATUS FILTER
        self.s_status = ctk.CTkComboBox(sf, values=["Active", "Out", "All"], width=120)
        self.s_status.set("Active")  # default = only Active students दिखाए
        self.s_status.grid(row=0, column=4, padx=10)

        ctk.CTkButton(
            sf,
            text="Search",
            fg_color="#00b8ff",
            hover_color="#0091cc",
            command=self.load_data
        ).grid(row=0, column=5, padx=10)

    # ---------------- COUNT LABEL ----------------
    def build_count(self):
        self.count_label = ctk.CTkLabel(
            self,
            text="Total Students: 0",
            font=("Arial", 18, "bold"),
            text_color="#c7d0e0"
        )
        self.count_label.pack(anchor="w", padx=30)

    # ---------------- PAGINATION ----------------
    def build_pagination(self):
        pag = ctk.CTkFrame(self, fg_color="#1b1e2b")
        pag.pack(fill="x", padx=30, pady=(0, 10))

        ctk.CTkButton(pag, text="◀ Prev", width=110, command=self.prev_page).pack(side="left", padx=5)

        self.page_label = ctk.CTkLabel(pag, text="Page 1", font=("Arial", 16), text_color="white")
        self.page_label.pack(side="left", padx=10)

        ctk.CTkButton(pag, text="Next ▶", width=110, command=self.next_page).pack(side="left", padx=5)

        ctk.CTkLabel(pag, text="Rows:", font=("Arial", 16)).pack(side="left", padx=10)

        self.page_size_box = ctk.CTkComboBox(
            pag, values=["50", "100", "All"], width=120, command=self.change_page_size
        )
        self.page_size_box.set("50")
        self.page_size_box.pack(side="left", padx=5)

    # ---------------- TABLE AREA ----------------
    def build_table(self):
        container = ctk.CTkFrame(self, fg_color="#1b1e2b", corner_radius=20)
        container.pack(fill="both", expand=True, padx=30, pady=(5, 20))

        self.table_outer_scroll = ctk.CTkScrollableFrame(
            container, fg_color="transparent", orientation="horizontal", height=550
        )
        self.table_outer_scroll.pack(fill="both", expand=True, padx=10, pady=10)

        self.table_canvas = ctk.CTkScrollableFrame(
            self.table_outer_scroll, fg_color="transparent", height=550
        )
        self.table_canvas.pack(side="left", anchor="nw")
        self.table_canvas._parent_canvas.configure(width=1450)

        header = ctk.CTkFrame(self.table_canvas, fg_color="#252734")
        header.pack(fill="x", pady=3)

        headings = ["ID", "Adm No", "Name", "Father", "Mobile", "Class", "Sec", "Actions"]
        widths = [70, 170, 150, 150, 150, 120, 60, 260]

        for h, w in zip(headings, widths):
            ctk.CTkLabel(header, text=h, width=w, font=("Arial", 16, "bold"), anchor="w").pack(side="left", padx=6, pady=8)

        self.rows_frame = ctk.CTkFrame(self.table_canvas, fg_color="transparent")
        self.rows_frame.pack(fill="x", expand=True)

    # ---------------- LOAD DATA ----------------
    def load_data(self):
        for w in self.rows_frame.winfo_children():
            w.destroy()

        name = self.s_name.get().strip()
        mobile = self.s_mobile.get().strip()
        class_ = self.s_class.get().strip()
        section = self.s_section.get().strip()
        status_filter = self.s_status.get().strip()

        query = """
        SELECT id, admission_no, name, father_name, phone, class, section, status
        FROM students WHERE 1=1
        """
        params = []

        # STATUS FILTER
        if status_filter == "Active":
            query += " AND status = 'Active'"
        elif status_filter == "Out":
            query += " AND status = 'Out'"
        # If "All": no filter (both show)

        if name:
            query += " AND name LIKE ?"
            params.append(f"%{name}%")

        if mobile:
            query += " AND phone LIKE ?"
            params.append(f"%{mobile}%")

        if class_:
            query += " AND class=?"
            params.append(class_)

        if section:
            query += " AND section=?"
            params.append(section)

        query += " ORDER BY id DESC"

        if self.page_size:
            start = (self.page - 1) * self.page_size
            query += " LIMIT ? OFFSET ?"
            params.extend([self.page_size, start])

        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute(query, params)
        rows = c.fetchall()

        c.execute("SELECT COUNT(*) FROM students WHERE status = 'Active'")
        total = c.fetchone()[0]
        conn.close()

        self.count_label.configure(text=f"Total Active Students: {total}")
        self.page_label.configure(text=f"Page {self.page}" if self.page_size else "All")

        for r in rows:
            row_frame = ctk.CTkFrame(self.rows_frame, fg_color="#20232f", corner_radius=10)
            row_frame.pack(fill="x", pady=4)

            values = [r[0], r[1], r[2], r[3], r[4], r[5], r[6]]
            widths = [70, 170, 150, 150, 150, 120, 60]

            for v, w in zip(values, widths):
                ctk.CTkLabel(row_frame, text=v, width=w, font=("Arial", 15), text_color="#e0e0e0", anchor="w").pack(side="left", padx=6, pady=8)

            action = ctk.CTkFrame(row_frame, fg_color="transparent")
            action.pack(side="left", padx=6)
            sid = r[0]

            ctk.CTkButton(action, text="View", width=75, fg_color="#0099ff", hover_color="#0077cc",
                          command=lambda s_id=sid: self.open_profile_callback(s_id)).pack(side="left", padx=3)

            ctk.CTkButton(action, text="Edit", width=75, fg_color="#ffb300", hover_color="#e09a00",
                          command=lambda s_id=sid: self.open_edit_callback(s_id)).pack(side="left", padx=3)

            ctk.CTkButton(action, text="Delete", width=75, fg_color="#dc2626", hover_color="#a10f0f",
                          command=lambda s_id=sid: self.delete_student(s_id)).pack(side="left", padx=3)

    # ---------------- PAGINATION ----------------
    def next_page(self):
        if self.page_size:
            self.page += 1
            self.load_data()

    def prev_page(self):
        if self.page > 1 and self.page_size:
            self.page -= 1
            self.load_data()

    def change_page_size(self, val):
        self.page_size = None if val == "All" else int(val)
        self.page = 1
        self.load_data()

    # ---------------- DELETE STUDENT ----------------
    def delete_student(self, student_id):
        if not messagebox.askyesno("Confirm", "Delete this student?"):
            return

        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("DELETE FROM students WHERE id=?", (student_id,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Deleted", "Student removed successfully!")
        self.load_data()

    # ---------------- PDF EXPORT ----------------
    def print_pdf(self):
        rows = self.get_rows()
        if not rows:
            messagebox.showerror("Error", "No students to print!")
            return

        filename = f"student_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
        styles = getSampleStyleSheet()

        elements = [
            Paragraph("STUDENT LIST", styles["Title"]),
            Paragraph("", styles["Normal"])
        ]

        data = [["ID", "Adm No", "Name", "Father", "Mobile", "Class", "Section"]]
        for r in rows:
            data.append([str(r[0]), r[1], r[2], r[3], r[4], r[5], r[6]])

        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b1e2b")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ]))

        elements.append(table)
        doc.build(elements)

        messagebox.showinfo("Saved", f"PDF saved: {filename}")

    # ---------------- FETCH ROWS FOR PDF ----------------
    def get_rows(self):
        status_filter = self.s_status.get().strip()
        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        if status_filter == "Active":
            c.execute("SELECT id, admission_no, name, father_name, phone, class, section FROM students WHERE status='Active'")
        elif status_filter == "Out":
            c.execute("SELECT id, admission_no, name, father_name, phone, class, section FROM students WHERE status='Out'")
        else:
            c.execute("SELECT id, admission_no, name, father_name, phone, class, section FROM students")
        rows = c.fetchall()
        conn.close()
        return rows
