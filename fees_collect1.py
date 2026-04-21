# fees_collect.py
# Ready-to-use final version with Payment Mode support and Cash/Bank Book sync.

import os
import webbrowser
import subprocess
import sqlite3
from datetime import datetime
from tkinter import messagebox
import customtkinter as ctk
from urllib.parse import quote_plus

# Import receipt generator
try:
    from receipt_maker import generate_and_open_receipt
except Exception as e:
    generate_and_open_receipt = None
    print("Warning: receipt_maker import failed:", e)

DB = "students.db"
OUT_FOLDER = "receipts_out"


class FeeCollect(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback

        self.current_student = None
        self.cb_vars = {}
        self.selected_months = {}
        self.last_generated_pdf = None
        self.last_generated_html = None
        self.last_payment_items = None
        self.last_payment_total = 0.0

        self.build_ui()

    # ---------------- BACK ----------------
    def back(self):
        if self.back_callback:
            self.back_callback()

    # ---------------- MAIN UI ----------------
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=12)
        ctk.CTkButton(header, text="Back", command=self.back, fg_color="#333355").pack(
            side="left"
        )
        ctk.CTkLabel(
            header,
            text="COLLECT FEE",
            font=("Montserrat", 24, "bold"),
            text_color="#00e4ff",
        ).pack(side="left", padx=10)

        panel = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        panel.pack(fill="x", padx=20, pady=(10, 5))

        self.search_type = ctk.CTkComboBox(
            panel, values=["Name", "Admission No", "Phone"], width=180
        )
        self.search_type.set("Name")
        self.search_type.grid(row=0, column=0, padx=8, pady=12)

        self.search_entry = ctk.CTkEntry(panel, width=360, placeholder_text="Enter search")
        self.search_entry.grid(row=0, column=1, padx=8)

        ctk.CTkButton(
            panel, text="SEARCH STUDENT", fg_color="#00b8ff", command=self.search_student
        ).grid(row=0, column=2, padx=8)

        self.result_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.result_frame.pack(fill="both", expand=True, padx=20, pady=(6, 12))

    # ---------------- SEARCH STUDENT ----------------
    def search_student(self):
        for w in self.result_frame.winfo_children():
            w.destroy()

        qval = self.search_entry.get().strip()
        if not qval:
            messagebox.showwarning("Required", "Enter search value!")
            return

        field = self.search_type.get()
        if field == "Name":
            query = """
                SELECT id, admission_no, name, class, section, phone, father_name
                FROM students WHERE name LIKE ?
            """
            params = (f"%{qval}%",)
        elif field == "Admission No":
            query = """
                SELECT id, admission_no, name, class, section, phone, father_name
                FROM students WHERE admission_no = ?
            """
            params = (qval,)
        else:
            query = """
                SELECT id, admission_no, name, class, section, phone, father_name
                FROM students WHERE phone = ?
            """
            params = (qval,)

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()

        if not rows:
            ctk.CTkLabel(
                self.result_frame,
                text="Student Not Found!",
                text_color="#ff6b6b",
                font=("Arial", 14),
            ).pack(pady=30)
            return

        if len(rows) == 1:
            self.show_student_detail(rows[0])
        else:
            ctk.CTkLabel(
                self.result_frame,
                text="Multiple Students Found - Select",
                text_color="#ffd93d",
                font=("Arial", 14),
            ).pack(pady=10)
            for r in rows:
                self.render_student_row(r)

    def render_student_row(self, row):
        sid, adm, name, cl, sec, phone, father_name = row
        frame = ctk.CTkFrame(self.result_frame, fg_color="#1e1e2e", corner_radius=8)
        frame.pack(fill="x", padx=12, pady=6)

        ctk.CTkLabel(
            frame,
            text=f"{adm} | {name} | Class {cl}-{sec}",
            font=("Arial", 13),
            text_color="#fff",
        ).pack(side="left", padx=10, pady=8)

        ctk.CTkButton(
            frame, text="Select", fg_color="#00b8ff", command=lambda r=row: self.show_student_detail(r)
        ).pack(side="right", padx=10)

    # ---------------- SHOW DETAIL FULL ----------------
    def show_student_detail(self, stu_row):
        for w in self.result_frame.winfo_children():
            w.destroy()

        self.cb_vars.clear()
        self.selected_months.clear()
        self.last_generated_pdf = None
        self.last_generated_html = None

        sid, adm, name, cl, sec, phone, father_name = stu_row
        self.current_student = {
            "id": sid,
            "admission_no": adm,
            "name": name,
            "class": cl,
            "section": sec,
            "phone": phone,
            "father_name": father_name or "",
        }

        container = ctk.CTkScrollableFrame(
            self.result_frame,
            fg_color="transparent",
            corner_radius=10,
            width=900,
            height=620,
        )
        container.pack(fill="both", expand=True, padx=12, pady=10)

        # Student Info
        info = ctk.CTkFrame(container, fg_color="#151521", corner_radius=8)
        info.pack(fill="x", padx=12, pady=6)
        ctk.CTkLabel(
            info,
            text=self.current_student["name"],
            font=("Arial", 18, "bold"),
            text_color="#27c557",
        ).pack(anchor="w", padx=12, pady=6)
        ctk.CTkLabel(
            info,
            text=(
                f"Class: {self.current_student['class']}-"
                f"{self.current_student['section']}   |   "
                f"Adm No: {self.current_student['admission_no']}"
            ),
            font=("Arial", 12),
            text_color="#ccc",
        ).pack(anchor="w", padx=12)

        # Pending Fees Title
        ctk.CTkLabel(
            container,
            text="Pending Fees",
            font=("Arial", 16, "bold"),
            text_color="#ffd93d",
        ).pack(anchor="w", padx=12, pady=(8, 6))

        # Pending fees scroll area
        month_box = ctk.CTkScrollableFrame(
            container, fg_color="#1e1e2e", corner_radius=8, width=860, height=320
        )
        month_box.pack(fill="both", expand=False, padx=12, pady=6)

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute(
            """
            SELECT id, title, amount, due_date
            FROM student_fees
            WHERE student_id=? AND status='pending'
            ORDER BY due_date
            """,
            (sid,),
        )
        fees = c.fetchall()
        conn.close()

        if not fees:
            ctk.CTkLabel(
                month_box,
                text="No pending fees",
                font=("Arial", 14),
                text_color="#aaa",
            ).pack(pady=18)
        else:
            for fee_id, title, amt, due in fees:
                rowf = ctk.CTkFrame(month_box, fg_color="transparent")
                rowf.pack(fill="x", pady=4, padx=6)
                var = ctk.BooleanVar(value=False)
                self.cb_vars[fee_id] = var
                cb = ctk.CTkCheckBox(
                    rowf,
                    text=f"{title} ({due})  –  ₹{amt}",
                    variable=var,
                    command=self.update_summary,
                )
                cb.pack(anchor="w", padx=8)

        # Summary frame
        self.summary_frame = ctk.CTkFrame(
            container, fg_color="#2d2d3d", corner_radius=8
        )
        self.summary_frame.pack(fill="x", padx=12, pady=10)
        self.summary_label = ctk.CTkLabel(
            self.summary_frame,
            text="No months selected.",
            font=("Arial", 13),
            text_color="#fff",
        )
        self.summary_label.pack(anchor="w", padx=12, pady=8)

        # PAYMENT MODE DROPDOWN
        pay_frame = ctk.CTkFrame(container, fg_color="#1c1c2a", corner_radius=8)
        pay_frame.pack(fill="x", padx=12, pady=(10, 4))

        ctk.CTkLabel(
            pay_frame,
            text="Select Payment Mode:",
            font=("Arial", 14),
            text_color="#00eaff",
        ).pack(side="left", padx=10, pady=10)

        self.payment_mode = ctk.CTkComboBox(
            pay_frame,
            values=["Cash", "UPI", "Card", "Cheque"],
            width=200,
        )
        self.payment_mode.set("Cash")
        self.payment_mode.pack(side="left", padx=10)

        # Action buttons
        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=6)

        ctk.CTkButton(
            actions, text="Select All", width=120, command=self._select_all
        ).pack(side="left", padx=6)
        ctk.CTkButton(
            actions, text="Clear All", width=120, command=self._clear_all
        ).pack(side="left", padx=6)
        ctk.CTkButton(
            actions,
            text="SUBMIT PAYMENT",
            fg_color="#27c557",
            width=180,
            command=self.submit_payment,
        ).pack(side="right", padx=6)

        self.whatsapp_holder = ctk.CTkFrame(container, fg_color="transparent")
        self.whatsapp_holder.pack(fill="x", padx=12, pady=(6, 12))

    def _select_all(self):
        for fid, var in self.cb_vars.items():
            var.set(True)
        self.update_summary()

    def _clear_all(self):
        for fid, var in self.cb_vars.items():
            var.set(False)
        self.update_summary()

    # ---------------- SUMMARY UPDATE ----------------
    def update_summary(self):
        self.selected_months.clear()
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        total = 0.0

        for fid, var in self.cb_vars.items():
            if var.get():
                c.execute(
                    "SELECT title, amount, due_date FROM student_fees WHERE id=?",
                    (fid,),
                )
                r = c.fetchone()
                if r:
                    self.selected_months[fid] = r
                    total += float(r[1])

        conn.close()

        if not self.selected_months:
            self.summary_label.configure(text="No months selected.")
        else:
            txt = "Selected Months:\n\n"
            for fid, (title, amt, due) in self.selected_months.items():
                txt += f"• {title} ({due}) → ₹{float(amt):.2f}\n"
            txt += f"\nTotal Payable: ₹{total:.2f}"
            self.summary_label.configure(text=txt)

    # ---------------- SUBMIT PAYMENT (WITH CASH/BANK BOOK) ----------------
    def submit_payment(self):
        if not self.selected_months:
            messagebox.showwarning("Required", "Please select at least one month!")
            return

        pay_mode = self.payment_mode.get()

        conn = sqlite3.connect(DB)
        c = conn.cursor()

        try:
            total = 0.0
            items = []

            # ====== FEES STATUS UPDATE + ITEMS LIST ======
            for fid, (title, amt, due) in self.selected_months.items():
                c.execute("UPDATE student_fees SET status='paid' WHERE id=?", (fid,))
                total += float(amt)
                items.append(
                    {
                        "particular": f"{title} ({due})",
                        "fees": float(amt),
                        "fine": 0.0,
                        "discount": 0.0,
                        "paid": float(amt),
                    }
                )

            payer_id = self.current_student["id"]

            # ====== PAYMENTS TABLE ENTRY ======
            c.execute(
                """
                INSERT INTO payments (student_fee_id, student_id, amount, mode, reference)
                VALUES (NULL, ?, ?, ?, ?)
                """,
                (payer_id, total, pay_mode, "Collected"),
            )
            payment_id = c.lastrowid
            paid_on = datetime.now().strftime("%Y-%m-%d")

            # ====== CASH / BANK BOOK IMPACT ======
            desc = f"Fees Receipt (Student {self.current_student.get('admission_no')})"

            if pay_mode == "Cash":
                c.execute(
                    """
                    INSERT INTO cash_book
                    (entry_date, description, cash_in, cash_out, ref_type, ref_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        paid_on,
                        desc,
                        total,  # cash_in
                        0.0,    # cash_out
                        "FEES",
                        payment_id,
                    ),
                )
            else:
                # Treat all non‑cash as bank side (UPI / Net Banking / Paytm / Cheque / Other)
                c.execute(
                    """
                    INSERT INTO bank_book
                    (entry_date, description, credit, debit, ref_type, ref_id)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        paid_on,
                        desc,
                        total,  # credit
                        0.0,    # debit
                        "FEES",
                        payment_id,
                    ),
                )

            conn.commit()
            conn.close()

            # ====== RECEIPT GENERATION ======
            receipt_no = datetime.now().strftime("R%Y%m%d%H%M%S")
            receipt_info = {
                "receipt_no": receipt_no,
                "receipt_date": datetime.now().strftime("%d-%b-%Y"),
                "admission_no": self.current_student.get("admission_no"),
                "class_sec": f"{self.current_student.get('class')}-{self.current_student.get('section')}",
                "inst_no": "NA",
                "inst_date": datetime.now().strftime("%d-%b-%Y"),
                "inst_bank": pay_mode,
                "student_name": self.current_student.get("name"),
                "father_name": self.current_student.get("father_name", ""),
                "narration": pay_mode,
                "logo_file": "logo.png",
                "school_name": "Green Valley Convent",
                "school_tag": "(A Sr. Sec. Co-ed. School Affiliated to CBSE, New Delhi)",
                "school_address": "Ahmadpur, Reti, Shahjahanpur, Uttar Pradesh 242001",
            }

            if generate_and_open_receipt is None:
                messagebox.showwarning(
                    "Receipt Maker Missing", "receipt_maker.py not found."
                )
                self.last_generated_pdf = None
                self.last_generated_html = None
                self.last_payment_total = total
            else:
                out = generate_and_open_receipt(
                    OUT_FOLDER,
                    receipt_info,
                    items,
                    open_pdf=True,
                    whatsapp_number=None,
                )

                self.last_generated_html = out.get("html")
                self.last_generated_pdf = out.get("pdf")
                self.last_payment_total = float(out.get("total", total))

            messagebox.showinfo(
                "Success", f"Payment recorded. Total ₹{total:.2f}. Receipt opened."
            )

            # Reload student fees
            self.show_student_detail(
                (
                    self.current_student["id"],
                    self.current_student["admission_no"],
                    self.current_student["name"],
                    self.current_student["class"],
                    self.current_student["section"],
                    self.current_student.get("phone"),
                    self.current_student.get("father_name", ""),
                )
            )

            self._show_send_whatsapp_button()

        except Exception as e:
            try:
                conn.rollback()
                conn.close()
            except Exception:
                pass
            messagebox.showerror("Error", str(e))

    # ---------------- Show WhatsApp Button ----------------
    def _show_send_whatsapp_button(self):
        for w in self.whatsapp_holder.winfo_children():
            w.destroy()

        info_lbl = ctk.CTkLabel(
            self.whatsapp_holder,
            text="Receipt generated. Send via WhatsApp:",
            font=("Arial", 13),
            text_color="#fff",
        )
        info_lbl.pack(side="left", padx=6)

        btn = ctk.CTkButton(
            self.whatsapp_holder,
            text="Send WhatsApp",
            fg_color="#25D366",
            width=160,
            command=self._send_whatsapp_flow,
        )
        btn.pack(side="left", padx=8)

        open_folder_btn = ctk.CTkButton(
            self.whatsapp_holder,
            text="Open Receipts Folder",
            width=170,
            command=self._open_receipts_folder,
        )
        open_folder_btn.pack(side="left", padx=6)

    def _open_receipts_folder(self):
        path = self.last_generated_pdf or self.last_generated_html or OUT_FOLDER

        if not os.path.exists(path):
            try:
                os.startfile(os.path.abspath(OUT_FOLDER))
            except Exception:
                webbrowser.open("file://" + os.path.abspath(OUT_FOLDER))
            return

        if os.path.isfile(path):
            try:
                subprocess.Popen(["explorer", "/select,", os.path.abspath(path)])
            except Exception:
                webbrowser.open("file://" + os.path.abspath(OUT_FOLDER))
        else:
            try:
                os.startfile(os.path.abspath(path))
            except Exception:
                webbrowser.open("file://" + os.path.abspath(path))

    # ---------------- Make WhatsApp Message ----------------
    def _send_whatsapp_flow(self):
        phone = self.current_student.get("phone", "")
        if not phone:
            messagebox.showwarning("No Phone", "Student has no phone number.")
            return

        ph = phone.strip().replace(" ", "")
        if ph.startswith("0"):
            ph = "91" + ph.lstrip("0")
        if ph.startswith("+"):
            ph = ph.lstrip("+")
        if not ph.isdigit():
            webbrowser.open("https://web.whatsapp.com")
            messagebox.showinfo("Manual Step", "Attach receipt manually.")
            self._open_receipts_folder()
            return

        pay_mode = self.payment_mode.get()
        student_name = self.current_student.get("name")
        adm_no = self.current_student.get("admission_no")
        total = float(self.last_payment_total)

        msg = (
            f"Fee Receipt\n"
            f"Student: {student_name}\n"
            f"Adm No: {adm_no}\n"
            f"Paid: ₹{total:.2f}\n"
            f"Mode: {pay_mode}\n"
            f"Receipt Attached."
        )

        url = f"https://web.whatsapp.com/send?phone={ph}&text={quote_plus(msg)}"
        webbrowser.open(url)

        self._open_receipts_folder()


# ------------------------- Standalone run -------------------------
if __name__ == "__main__":
    import tkinter as tk

    ctk.set_appearance_mode("dark")
    root = tk.Tk()
    root.geometry("1100x720")
    root.title("Fee Collect")
    frame = FeeCollect(root)
    frame.pack(fill="both", expand=True)
    root.mainloop()
