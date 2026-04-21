import customtkinter as ctk
import sqlite3
from tkinter import messagebox
import webbrowser
import tempfile
import os
import sys

# ================= RESOURCE PATH (EXE FIX) =================
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS  # EXE
    except:
        base_path = os.path.abspath(".")  # Normal
    return os.path.join(base_path, relative_path)

DB_FILE = "students.db"


class SalaryHistory(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#0e0f15")
        self.emp_map = {}
        self.build_filters()
        self.build_table()
        self.load_employees()
        self.load_data()

    # ================= FILTER =================
    def build_filters(self):
        f = ctk.CTkFrame(self, fg_color="#121317")
        f.pack(fill="x", padx=8, pady=6)

        ctk.CTkLabel(f, text="Employee").pack(side="left", padx=4)

        self.emp_combo = ctk.CTkComboBox(f, width=260, values=["All Employees"])
        self.emp_combo.pack(side="left", padx=6)
        self.emp_combo.set("All Employees")

        ctk.CTkLabel(f, text="Mobile").pack(side="left", padx=4)
        self.mobile_entry = ctk.CTkEntry(f, width=120)
        self.mobile_entry.pack(side="left", padx=4)

        ctk.CTkLabel(f, text="Month (YYYY-MM)").pack(side="left", padx=4)
        self.month_entry = ctk.CTkEntry(f, width=120)
        self.month_entry.pack(side="left", padx=4)

        ctk.CTkButton(f, text="Search", fg_color="#2196F3",
                      command=self.load_data).pack(side="left", padx=8)

        ctk.CTkButton(f, text="Clear", fg_color="#555",
                      command=self.clear_filters).pack(side="left", padx=4)

    def clear_filters(self):
        self.emp_combo.set("All Employees")
        self.mobile_entry.delete(0, "end")
        self.month_entry.delete(0, "end")
        self.load_data()

    # ================= EMPLOYEE LOAD =================
    def load_employees(self):
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("SELECT id, full_name FROM employees")
        rows = c.fetchall()
        conn.close()

        values = ["All Employees"]
        self.emp_map.clear()

        for emp_id, name in rows:
            key = f"{emp_id} - {name}"
            values.append(key)
            self.emp_map[key] = emp_id

        self.emp_combo.configure(values=values)

    # ================= TABLE =================
    def build_table(self):
        wrapper = ctk.CTkFrame(self)
        wrapper.pack(fill="both", expand=True, padx=8, pady=6)

        self.canvas = ctk.CTkCanvas(wrapper, bg="#0e0f15", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")

        v_scroll = ctk.CTkScrollbar(wrapper, command=self.canvas.yview)
        v_scroll.grid(row=0, column=1, sticky="ns")

        h_scroll = ctk.CTkScrollbar(wrapper, orientation="horizontal",
                                    command=self.canvas.xview)
        h_scroll.grid(row=1, column=0, sticky="ew")

        self.canvas.configure(yscrollcommand=v_scroll.set,
                              xscrollcommand=h_scroll.set)

        wrapper.grid_rowconfigure(0, weight=1)
        wrapper.grid_columnconfigure(0, weight=1)

        self.table_frame = ctk.CTkFrame(self.canvas, fg_color="#121317")
        self.canvas.create_window((0, 0), window=self.table_frame, anchor="nw")

        self.table_frame.bind("<Configure>",
                              lambda e: self.canvas.configure(
                                  scrollregion=self.canvas.bbox("all")))

    # ================= LOAD DATA =================
    def load_data(self):
        for w in self.table_frame.winfo_children():
            w.destroy()

        emp_val = self.emp_combo.get()
        emp_id = self.emp_map.get(emp_val)
        mobile = self.mobile_entry.get().strip()
        month = self.month_entry.get().strip()

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        query = """
        SELECT sh.id, sh.employee_id, e.full_name, sh.month,
               IFNULL(e.salary,0), IFNULL(sh.gross,0),
               IFNULL(sh.net_pay,0), sh.paid_at
        FROM salary_history sh
        LEFT JOIN employees e ON e.id = sh.employee_id
        WHERE IFNULL(sh.is_deleted,0)=0
        """

        params = []

        if emp_id:
            query += " AND sh.employee_id=?"
            params.append(emp_id)

        if mobile:
            query += " AND e.phone LIKE ?"
            params.append(f"%{mobile}%")

        if month:
            query += " AND sh.month=?"
            params.append(month)

        query += " ORDER BY sh.id DESC"

        c.execute(query, params)
        rows = c.fetchall()
        conn.close()

        headers = ["ID", "Emp ID", "Name", "Month",
                   "Basic", "Gross", "Net", "Paid At", "Action"]

        widths = [60, 80, 220, 100, 120, 120, 120, 160, 220]

        header = ctk.CTkFrame(self.table_frame, fg_color="#252734")
        header.pack(fill="x")

        for h, w in zip(headers, widths):
            ctk.CTkLabel(header, text=h, width=w,
                         font=("Arial", 12, "bold"),
                         anchor="w").pack(side="left", padx=4)

        for r in rows:
            row = ctk.CTkFrame(self.table_frame, fg_color="#1b1e2b")
            row.pack(fill="x", pady=2)

            for val, w in zip(r, widths[:-1]):
                ctk.CTkLabel(row, text=str(val),
                             width=w, anchor="w").pack(side="left", padx=4)

            btns = ctk.CTkFrame(row, fg_color="transparent", width=220)
            btns.pack(side="left", padx=4)

            ctk.CTkButton(btns, text="Print", width=90,
                          fg_color="#4CAF50",
                          command=lambda sid=r[0]: self.print_salary(sid)
                          ).pack(side="left", padx=4)

            ctk.CTkButton(btns, text="Delete", width=90,
                          fg_color="#e53935",
                          command=lambda sid=r[0]: self.delete_record(sid)
                          ).pack(side="left", padx=4)

    # ================= DELETE =================
    def delete_record(self, sid):
        if not messagebox.askyesno("Confirm", "Move salary to bin?"):
            return

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute("UPDATE salary_history SET is_deleted=1 WHERE id=?", (sid,))
        conn.commit()
        conn.close()

        self.load_data()

    # ================= PRINT =================
    def print_salary(self, sid):
        logo_path = resource_path("src/logo.png").replace("\\", "/")

        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()

        c.execute("""
        SELECT e.employee_id, e.full_name, e.phone,
               IFNULL(e.job_title,''), sh.month,
               IFNULL(e.salary,0), IFNULL(sh.gross,0),
               (IFNULL(sh.gross,0)-IFNULL(sh.net_pay,0)),
               IFNULL(sh.net_pay,0), sh.paid_at
        FROM salary_history sh
        LEFT JOIN employees e ON e.id = sh.employee_id
        WHERE sh.id=?
        """, (sid,))

        r = c.fetchone()
        conn.close()

        if not r:
            messagebox.showerror("Error", "Record not found")
            return

        html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Salary Slip</title>

<style>
body {{
    background:#eef1ff;
    font-family:Arial;
}}

.slip {{
    width:850px;
    margin:30px auto;
    background:#fff;
    border-radius:12px;
    padding:25px;
    border:2px solid #4f5dff;
    box-shadow:0 6px 18px rgba(0,0,0,0.1);
}}

.header {{
    text-align:center;
    border-bottom:2px solid #ddd;
    padding-bottom:12px;
    position:relative;
}}

.logo {{
    position:absolute;
    left:0;
    top:5px;
}}

.logo img {{
    height:65px;
}}

.company h1 {{
    margin:0;
    font-size:24px;
    color:#1e2aa8;
    letter-spacing:1px;
}}

.company p {{
    margin:3px 0;
    font-size:13px;
    color:#444;
}}

.salary {{
    width:100%;
    border-collapse:collapse;
    margin-top:30px;
    text-align:center;
}}

.salary th {{
    background:#e6e9ff;
    padding:12px;
    font-size:14px;
    border-bottom:2px solid #ccc;
}}

.salary td {{
    padding:12px;
    border-bottom:1px solid #ddd;
    font-size:14px;
}}

.salary td:first-child {{
    text-align:left;
    padding-left:20px;
}}

.total-row td {{
    font-weight:bold;
    border-top:2px solid #000;
}}

.net {{
    color:#1b5e20;
    font-size:18px;
    font-weight:bold;
}}

.signatures {{
    display:flex;
    justify-content:space-between;
    margin-top:70px;
    text-align:center;
}}

.sign-box {{
    width:30%;
}}

.sign-line {{
    border-top:1px solid #000;
    margin:25px auto 5px;
    width:180px;
}}

.sign-title {{
    font-size:13px;
    color:#333;
}}

.sign-sub {{
    font-size:11px;
    color:#666;
}}
</style>
</head>

<body onload="window.print()">

<div class="slip">

<!-- HEADER -->
<div class="header">

    <div class="logo">
        <img src="file:///{logo_path}">
    </div>

    <div class="company">
        <h1>R.V.S. PUBLIC SCHOOL</h1>
        <p><b>(Co-Educational | U.P. Board, Prayagraj)</b></p>
        <p>Azadnagar, Jalalabad, Shahjahanpur (U.P.) - 242221</p>
        <p>📞 +91  9026434888, 9451105777</p>
    </div>

</div>

<!-- TABLE -->
<table class="salary">
<tr>
    <th>Particular</th>
    <th>Earnings (₹)</th>
    <th>Deductions (₹)</th>
</tr>

<tr>
    <td>Basic Salary</td>
    <td>{r[5]:,.2f}</td>
    <td>-</td>
</tr>

<tr>
    <td>Gross Salary</td>
    <td>{r[6]:,.2f}</td>
    <td>-</td>
</tr>

<tr>
    <td>Deductions</td>
    <td>-</td>
    <td>{r[7]:,.2f}</td>
</tr>

<tr class="total-row">
    <td><b>Net Salary</b></td>
    <td colspan="2" class="net">₹ {r[8]:,.2f}</td>
</tr>

</table>

<!-- SIGNATURE -->
<div class="signatures">

    <div class="sign-box">
        <div class="sign-line"></div>
        <div class="sign-title">Employee Signature</div>
    </div>

    <div class="sign-box">
        <div class="sign-line"></div>
        <div class="sign-title">Checked By</div>
    </div>

    <div class="sign-box">
        <div class="sign-line"></div>
        <div class="sign-title">Authorized Signatory</div>
        <div class="sign-sub">For R.V.S. PUBLIC SCHOOL</div>
    </div>

</div>

</div>
</body>
</html>
"""

        with tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8") as f:
            f.write(html)

        webbrowser.open("file:///" + f.name.replace("\\", "/"))


# ================= MAIN =================
if __name__ == "__main__":
    app = ctk.CTk()
    app.geometry("1250x700")
    SalaryHistory(app).pack(fill="both", expand=True)
    app.mainloop()