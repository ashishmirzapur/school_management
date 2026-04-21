import customtkinter as ctk
import sqlite3
from tkinter import messagebox


class OutStudentPage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0e0f15")
        self.back_callback = back_callback

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=20)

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
            text="OUT STUDENT",
            font=("Montserrat", 40, "bold"),
            text_color="#ff7675"
        ).pack(side="left", padx=10)

        # Search area
        sf = ctk.CTkFrame(self, fg_color="#1b1e2b", corner_radius=15)
        sf.pack(fill="x", padx=30, pady=10)

        self.s_name = ctk.CTkEntry(sf, width=220, placeholder_text="Search by Name")
        self.s_name.grid(row=0, column=0, padx=10, pady=10)

        self.s_adm = ctk.CTkEntry(sf, width=150, placeholder_text="Adm No")
        self.s_adm.grid(row=0, column=1, padx=10, pady=10)

        ctk.CTkButton(
            sf,
            text="Search",
            fg_color="#00b8ff",
            hover_color="#0091cc",
            command=self.load_students
        ).grid(row=0, column=2, padx=10, pady=10)

        # Table area
        container = ctk.CTkFrame(self, fg_color="#1b1e2b", corner_radius=20)
        container.pack(fill="both", expand=True, padx=30, pady=(5, 20))

        self.table = ctk.CTkScrollableFrame(container, fg_color="transparent")
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        header_row = ctk.CTkFrame(self.table, fg_color="#252734")
        header_row.pack(fill="x", pady=3)

        headings = ["ID", "Adm No", "Name", "Class", "Status", "Action"]
        widths = [60, 140, 200, 120, 120, 140]

        for h, w in zip(headings, widths):
            ctk.CTkLabel(
                header_row,
                text=h,
                width=w,
                font=("Arial", 16, "bold"),
                anchor="w"
            ).pack(side="left", padx=6, pady=8)

        self.rows_frame = ctk.CTkFrame(self.table, fg_color="transparent")
        self.rows_frame.pack(fill="x", expand=True)

        self.load_students()

    def load_students(self):
        # Clear old rows
        for w in self.rows_frame.winfo_children():
            w.destroy()

        name = self.s_name.get().strip()
        adm = self.s_adm.get().strip()

        query = """
        SELECT id, admission_no, name, class, status
        FROM students
        WHERE 1=1
        """
        params = []

        if name:
            query += " AND name LIKE ?"
            params.append(f"%{name}%")
        if adm:
            query += " AND admission_no LIKE ?"
            params.append(f"%{adm}%")

        query += " ORDER BY id DESC"

        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()

        for r in rows:
            row_frame = ctk.CTkFrame(self.rows_frame, fg_color="#20232f", corner_radius=10)
            row_frame.pack(fill="x", pady=4)

            status = r[4]
            if status in (None, "", " "):
                status = "Active"

            values = [r[0], r[1], r[2], r[3], status]
            widths = [60, 140, 200, 120, 120]

            for v, w in zip(values, widths):
                ctk.CTkLabel(
                    row_frame,
                    text=v,
                    width=w,
                    font=("Arial", 15),
                    text_color="#e0e0e0",
                    anchor="w"
                ).pack(side="left", padx=6, pady=8)

            # If already OUT -> Disable button
            if status == "Out":
                ctk.CTkButton(
                    row_frame,
                    text="Already OUT",
                    width=140,
                    fg_color="#555",
                    state="disabled"
                ).pack(side="left", padx=6, pady=8)
            else:
                ctk.CTkButton(
                    row_frame,
                    text="Mark as OUT",
                    width=140,
                    fg_color="#ff6b6b",
                    hover_color="#d64545",
                    command=lambda sid=r[0]: self.mark_out(sid)
                ).pack(side="left", padx=6, pady=8)

    def mark_out(self, student_id):
        if not messagebox.askyesno("Confirm", "Are you sure to mark this student as OUT?"):
            return

        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        c.execute("UPDATE students SET status = 'Out' WHERE id = ?", (student_id,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Done", "Student marked as OUT successfully.")
        self.load_students()
