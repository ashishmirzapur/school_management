# attendance_management.py
import customtkinter as ctk
import sqlite3
from tkinter import messagebox, filedialog
from datetime import datetime, date
import csv
import os

DB_FILE = "students.db"

class AttendancePage(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0e0f15")
        self.back_callback = back_callback

        # Ensure attendance table exists
        self.ensure_table()

        # UI state
        self.selected_emp_id = None
        self.selected_date = date.today()

        # Build UI
        self.build_header()
        self.build_controls()
        self.build_today_list()

        self.load_employees()
        self.load_today_attendance()

    # -----------------------------------------------------------
    # CREATE TABLE
    # -----------------------------------------------------------
    def ensure_table(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            attendance_date TEXT,
            status TEXT,
            note TEXT,
            marked_at TEXT
        )
        """)
        conn.commit()
        conn.close()

    # -----------------------------------------------------------
    # HEADER
    # -----------------------------------------------------------
    def build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=12)

        if self.back_callback:
            ctk.CTkButton(header, text="← Back", width=100,
                          command=self.back_callback).pack(side="left", padx=8)

        ctk.CTkLabel(
            header,
            text="EMPLOYEE ATTENDANCE",
            font=("Montserrat", 30, "bold"),
            text_color="#00e4ff"
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            header,
            text="Export Month CSV",
            fg_color="#27c557",
            command=self.export_month_csv
        ).pack(side="right", padx=8)

    # -----------------------------------------------------------
    # CONTROLS
    # -----------------------------------------------------------
    def build_controls(self):
        ctrl = ctk.CTkFrame(self, fg_color="#121317", corner_radius=12)
        ctrl.pack(fill="x", padx=20, pady=(0, 12))

        # Employee dropdown
        ctk.CTkLabel(ctrl, text="Employee:", font=("Arial", 14)).grid(
            row=0, column=0, padx=8, pady=10, sticky="w"
        )

        self.emp_combo = ctk.CTkComboBox(
            ctrl, values=[], width=360,
            command=self.on_employee_select   # FIXED
        )
        self.emp_combo.grid(row=0, column=1, padx=8, pady=10, sticky="w")
        self.emp_combo.set("Select employee")

        # Date
        ctk.CTkLabel(ctrl, text="Date:", font=("Arial", 14)).grid(
            row=0, column=2, padx=8, pady=10, sticky="w"
        )

        self.date_entry = ctk.CTkEntry(ctrl, width=160)
        self.date_entry.grid(row=0, column=3, padx=8, pady=10)
        self.date_entry.insert(0, self.selected_date.strftime("%Y-%m-%d"))

        # Status buttons
        btn_frame = ctk.CTkFrame(ctrl, fg_color="transparent")
        btn_frame.grid(row=1, column=0, columnspan=4, pady=10)

        ctk.CTkButton(btn_frame, text="Mark Present", width=140,
                      command=lambda: self.mark_attendance("Present")).pack(side="left", padx=6)

        ctk.CTkButton(btn_frame, text="Mark Absent", width=140,
                      fg_color="#dc2626", hover_color="#a10f0f",
                      command=lambda: self.mark_attendance("Absent")).pack(side="left", padx=6)

        ctk.CTkButton(btn_frame, text="Half-Day", width=140,
                      fg_color="#ffb300", hover_color="#e09a00",
                      command=lambda: self.mark_attendance("Half")).pack(side="left", padx=6)

        # Note
        ctk.CTkLabel(ctrl, text="Note (optional):", font=("Arial", 12)).grid(
            row=2, column=0, padx=8, pady=6, sticky="w"
        )

        self.note_entry = ctk.CTkEntry(ctrl, width=600)
        self.note_entry.grid(row=2, column=1, columnspan=3, padx=8, pady=6, sticky="w")

    # -----------------------------------------------------------
    # DROPDOWN SELECTION
    # -----------------------------------------------------------
    def on_employee_select(self, value=None):
        if value is None:
            value = self.emp_combo.get()

        try:
            emp_id = int(value.split(" - ")[0])
            self.selected_emp_id = emp_id
        except:
            self.selected_emp_id = None

    # -----------------------------------------------------------
    # TABLE HEADER
    # -----------------------------------------------------------
    def build_today_list(self):
        self.list_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        t_header = ctk.CTkFrame(self.list_frame, fg_color="#252734")
        t_header.pack(fill="x", pady=3)

        cols = ["ID", "Emp ID", "Name", "Status", "Note", "Marked At", "Action"]
        widths = [60, 120, 240, 120, 260, 180, 120]

        for c, w in zip(cols, widths):
            ctk.CTkLabel(t_header, text=c, width=w,
                         font=("Arial", 13, "bold"), anchor="w").pack(side="left", padx=6, pady=8)

        self.rows_container = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        self.rows_container.pack(fill="both", expand=True)

    def clear_rows(self):
        for w in self.rows_container.winfo_children():
            w.destroy()

    # -----------------------------------------------------------
    # LOAD EMPLOYEES
    # -----------------------------------------------------------
    def load_employees(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id, employee_id, full_name FROM employees ORDER BY full_name")
        rows = c.fetchall()
        conn.close()

        values = []
        for r in rows:
            emp_db_id = r[0]
            name = r[2] or ""
            values.append(f"{emp_db_id} - {name}")

        if values:
            self.emp_combo.configure(values=values)
        else:
            self.emp_combo.configure(values=["No employees found"])
            self.emp_combo.set("No employees found")

    # -----------------------------------------------------------
    # LOAD TODAY
    # -----------------------------------------------------------
    def load_today_attendance(self):
        self.clear_rows()
        target_date = self.date_entry.get().strip()

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("""
        SELECT a.id, a.employee_id, e.full_name, a.status, a.note, a.marked_at
        FROM attendance a
        LEFT JOIN employees e ON e.id = a.employee_id
        WHERE attendance_date = ?
        ORDER BY a.id DESC
        """, (target_date,))
        rows = c.fetchall()
        conn.close()

        for r in rows:
            row_frame = ctk.CTkFrame(self.rows_container, fg_color="#20232f", corner_radius=8)
            row_frame.pack(fill="x", pady=4, padx=4)

            labels = [r[0], r[1], r[2] or "Unknown", r[3], r[4] or "", r[5] or ""]
            widths = [60, 120, 240, 120, 260, 180]

            for val, w in zip(labels, widths):
                ctk.CTkLabel(row_frame, text=str(val), width=w,
                             font=("Arial", 13), anchor="w").pack(side="left", padx=6, pady=8)

            action_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
            action_frame.pack(side="left", padx=6)

            aid = r[0]
            ctk.CTkButton(action_frame, text="Edit", width=80,
                          command=lambda a=aid: self.edit_mark(a)).pack(side="left", padx=3)

            ctk.CTkButton(action_frame, text="Delete", width=80, fg_color="#dc2626",
                          hover_color="#a10f0f", command=lambda a=aid: self.delete_mark(a)).pack(side="left", padx=3)

    # -----------------------------------------------------------
    # MARK ATTENDANCE
    # -----------------------------------------------------------
    def mark_attendance(self, status):
        if not self.selected_emp_id:
            messagebox.showerror("Error", "Please select an employee.")
            return

        dt = self.date_entry.get().strip()
        try:
            datetime.strptime(dt, "%Y-%m-%d")
        except:
            messagebox.showerror("Error", "Date must be YYYY-MM-DD")
            return

        note = self.note_entry.get().strip()
        marked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        # If attendance exists, update
        c.execute("SELECT id FROM attendance WHERE employee_id=? AND attendance_date=?",
                  (self.selected_emp_id, dt))
        found = c.fetchone()

        if found:
            c.execute("""
                UPDATE attendance SET status=?, note=?, marked_at=? WHERE id=?
            """, (status, note, marked_at, found[0]))
        else:
            c.execute("""
                INSERT INTO attendance (employee_id, attendance_date, status, note, marked_at)
                VALUES (?, ?, ?, ?, ?)
            """, (self.selected_emp_id, dt, status, note, marked_at))

        conn.commit()
        conn.close()

        self.load_today_attendance()
        self.note_entry.delete(0, "end")
        messagebox.showinfo("Success", f"Marked {status}")

    # -----------------------------------------------------------
    # EDIT ATTENDANCE
    # -----------------------------------------------------------
    def edit_mark(self, attendance_id):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT status FROM attendance WHERE id=?", (attendance_id,))
        row = c.fetchone()

        if not row:
            conn.close()
            messagebox.showerror("Error", "Record not found")
            return

        current = row[0]
        order = ["Present", "Half", "Absent"]
        new_status = order[(order.index(current) + 1) % len(order)]

        c.execute("UPDATE attendance SET status=?, marked_at=? WHERE id=?",
                  (new_status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                   attendance_id))
        conn.commit()
        conn.close()

        self.load_today_attendance()
        messagebox.showinfo("Updated", f"Changed to {new_status}")

    # -----------------------------------------------------------
    # DELETE
    # -----------------------------------------------------------
    def delete_mark(self, attendance_id):
        if not messagebox.askyesno("Confirm", "Delete this attendance entry?"):
            return

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("DELETE FROM attendance WHERE id=?", (attendance_id,))
        conn.commit()
        conn.close()

        self.load_today_attendance()
        messagebox.showinfo("Deleted", "Attendance removed.")

    # -----------------------------------------------------------
    # EXPORT CSV
    # -----------------------------------------------------------
    def export_month_csv(self):
        month_str = ctk.CTkInputDialog(
            text="Enter month (YYYY-MM):", title="Export"
        ).get_input()

        if not month_str:
            return

        try:
            datetime.strptime(month_str + "-01", "%Y-%m-%d")
        except:
            messagebox.showerror("Error", "Invalid month.")
            return

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("""
        SELECT a.attendance_date, a.employee_id, e.full_name, a.status, a.note, a.marked_at
        FROM attendance a
        LEFT JOIN employees e ON e.id = a.employee_id
        WHERE substr(a.attendance_date,1,7)=?
        ORDER BY a.attendance_date
        """, (month_str,))
        rows = c.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo("Info", "No attendance for this month.")
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=f"attendance_{month_str}.csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not save_path:
            return

        with open(save_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Emp ID", "Name", "Status", "Note", "Marked At"])
            for r in rows:
                writer.writerow(r)

        messagebox.showinfo("Saved", "CSV Exported Successfully!")
