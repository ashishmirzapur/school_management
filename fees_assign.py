# fees_assign.py  -- Advanced (item-wise) compatible with fees_database.py
# Generates student_fees for Academic Year Apr->Mar with due day = 10 and format 'DD-Mon-YYYY'
import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from datetime import datetime, date
from tkcalendar import DateEntry
import calendar

DB = "students.db"
DUE_DAY = 10  # user selected 'C' -> day = 10


def ensure_db():
    try:
        conn = sqlite3.connect(DB)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.close()
    except Exception as e:
        print("DB Error in ensure_db:", e)


ensure_db()


def fmt_dd_mon_yyyy(d: date) -> str:
    return d.strftime("%d-%b-%Y")


def academic_year_start_from_date(d: date) -> date:
    """
    Given any date d, return the academic year start date (April 1) for that academic year.
    If d.month >= 4 => academic year starts on April 1 of d.year
    else => starts on April 1 of d.year - 1
    """
    if d.month >= 4:
        return date(d.year, 4, 1)
    else:
        return date(d.year - 1, 4, 1)


def add_months(orig_date: date, months: int) -> date:
    # helper to add months
    month = orig_date.month - 1 + months
    year = orig_date.year + month // 12
    month = month % 12 + 1
    day = min(orig_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


class FeeAssign(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback

        self.current_student = None
        self.selected_students = []
        self._row_checkboxes = []
        self.total_fee = 0.0

        self.build_ui()
        self._mode_changed()

    # ---------- BACK ----------
    def back(self):
        if self.back_callback:
            self.back_callback()

    # ---------- UI BUILD ----------
    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=12)

        ctk.CTkButton(
            header, text="← Back", command=self.back,
            fg_color="#333355", hover_color="#222244"
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="ASSIGN FEE (Advanced - Academic Year Apr→Mar)",
            font=("Montserrat", 18, "bold"), text_color="#00e4ff"
        ).pack(side="left", padx=12)

        # MODE SELECTION
        mode_frame = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        mode_frame.pack(fill="x", padx=30, pady=(12, 4))

        ctk.CTkLabel(mode_frame, text="Mode:", font=("Arial", 14)).pack(side="left", padx=12, pady=8)

        self.mode_var = ctk.StringVar(value="single")

        self.rb_single = ctk.CTkRadioButton(
            mode_frame, text="Select Student", variable=self.mode_var, value="single", command=self._mode_changed
        )
        self.rb_single.pack(side="left", padx=10)

        self.rb_class = ctk.CTkRadioButton(
            mode_frame, text="Select All Class", variable=self.mode_var, value="class", command=self._mode_changed
        )
        self.rb_class.pack(side="left", padx=10)

        # SEARCH PANEL
        self.search_frame = ctk.CTkFrame(self, fg_color="#121217", corner_radius=10)
        self.search_frame.pack(fill="x", padx=30, pady=8)

        # SINGLE MODE WIDGETS
        self.lbl_search_by = ctk.CTkLabel(self.search_frame, text="Search By:", font=("Arial", 14))
        self.search_type = ctk.CTkComboBox(self.search_frame, values=["Admission No", "Name", "Phone"], width=180)
        self.search_type.set("Admission No")

        self.search_entry = ctk.CTkEntry(self.search_frame, width=260, height=36, placeholder_text="Enter value...")
        self.btn_search = ctk.CTkButton(self.search_frame, text="SEARCH", width=120, height=36, fg_color="#00b8ff", command=self.search_student)

        # CLASS MODE WIDGETS
        self.lbl_class = ctk.CTkLabel(self.search_frame, text="Class:", font=("Arial", 14))
        self.class_combo = ctk.CTkComboBox(self.search_frame, values=["NUR","LKG","UKG"] + [str(i) for i in range(1,13)], width=100)
        self.class_combo.set("1")

        self.lbl_section = ctk.CTkLabel(self.search_frame, text="Section:", font=("Arial", 14))
        self.section_combo = ctk.CTkComboBox(self.search_frame, values=["A","B","C","D","E"], width=80)
        self.section_combo.set("A")

        self.btn_load_class = ctk.CTkButton(self.search_frame, text="LOAD CLASS", width=140, height=36, fg_color="#00b8ff", command=self.load_class_students)

        # MAIN SCROLL
        self.main_scroll = ctk.CTkScrollableFrame(self, fg_color="#0a0a14", corner_radius=10)
        self.main_scroll.pack(fill="both", expand=True, padx=30, pady=10)

        # INFO BOX
        self.info_box = ctk.CTkFrame(self.main_scroll, fg_color="#10101a", corner_radius=10)
        self.info_box.pack(fill="x", pady=10)
        ctk.CTkLabel(self.info_box, text="No student selected.", font=("Arial", 14), text_color="#888").pack(pady=18)

        # FORM
        form = ctk.CTkFrame(self.main_scroll, fg_color="#121217", corner_radius=10)
        form.pack(fill="x", pady=10)

        ctk.CTkLabel(form, text="Fee Structure:", font=("Arial", 14)).grid(row=0, column=0, padx=12, pady=8, sticky="w")
        self.struct_box = ctk.CTkComboBox(form, values=self.get_structures(), width=320, command=self._on_structure_changed)
        self.struct_box.set("Select Structure")
        self.struct_box.grid(row=0, column=1, padx=12, pady=8, sticky="w")

        ctk.CTkLabel(form, text="Assign Date (used to select academic year):", font=("Arial", 14)).grid(row=1, column=0, padx=12, pady=8, sticky="w")
        # This date entry selects which academic year to generate for (we use its year for Apr->Mar)
        self.assign_picker = DateEntry(form, width=18, date_pattern="yyyy-mm-dd", background="black", foreground="white", borderwidth=2)
        self.assign_picker.set_date(date.today())
        self.assign_picker.grid(row=1, column=1, padx=12, pady=8, sticky="w")

        # Adjustment
        self.adj_frame = ctk.CTkFrame(form, fg_color="transparent")
        ctk.CTkLabel(self.adj_frame, text="Adjustment Type:", font=("Arial", 14)).grid(row=0, column=0, padx=12, pady=6, sticky="w")
        self.adj_type_box = ctk.CTkComboBox(self.adj_frame, values=["Concession","Deduction","Additional Charge"], width=180, command=self._adj_type_changed)
        self.adj_type_box.set("Concession")
        self.adj_type_box.grid(row=0, column=1, padx=12, pady=6, sticky="w")

        ctk.CTkLabel(self.adj_frame, text="Sub Type:", font=("Arial", 14)).grid(row=1, column=0, padx=12, pady=6, sticky="w")
        self.subtype_box = ctk.CTkComboBox(self.adj_frame, values=[], width=200)
        self.subtype_box.grid(row=1, column=1, padx=12, pady=6, sticky="w")

        ctk.CTkLabel(self.adj_frame, text="Amount:", font=("Arial", 14)).grid(row=2, column=0, padx=12, pady=6, sticky="w")
        self.amount_entry = ctk.CTkEntry(self.adj_frame, width=150, placeholder_text="0")
        self.amount_entry.grid(row=2, column=1, padx=12, pady=6, sticky="w")
        self.amount_entry.bind("<KeyRelease>", lambda e: self._update_summaries())

        ctk.CTkLabel(self.adj_frame, text="Remark:", font=("Arial", 14)).grid(row=3, column=0, padx=12, pady=6, sticky="w")
        self.remark_entry = ctk.CTkEntry(self.adj_frame, width=260, placeholder_text="Reason / Note")
        self.remark_entry.grid(row=3, column=1, padx=12, pady=6, sticky="w")

        self.adj_frame.grid(row=2, column=0, columnspan=2, padx=12, pady=8, sticky="ew")

        # Summaries
        self.lbl_recurring = ctk.CTkLabel(form, text="Recurring (monthly/quarterly/half/annual): 0 / 0 / 0 / 0", font=("Arial", 14))
        self.lbl_recurring.grid(row=3, column=0, padx=12, pady=4, sticky="w")

        self.lbl_one_time = ctk.CTkLabel(form, text="One-time total: ₹0.00", font=("Arial", 14))
        self.lbl_one_time.grid(row=3, column=1, padx=12, pady=4, sticky="w")

        self.lbl_periods = ctk.CTkLabel(form, text="1M: ₹0 | 3M: ₹0 | 6M: ₹0 | 1Y: ₹0", font=("Arial", 14))
        self.lbl_periods.grid(row=4, column=0, columnspan=2, padx=12, pady=4, sticky="w")

        self.btn_assign_single = ctk.CTkButton(form, text="ASSIGN FEE (Single)", width=170, fg_color="#28c76f", command=self.assign_single)
        self.btn_assign_single.grid(row=5, column=0, padx=12, pady=12, sticky="w")

        self.btn_assign_bulk = ctk.CTkButton(form, text="ASSIGN FEE TO SELECTED", width=220, fg_color="#1abc9c", command=self.assign_bulk)
        self.btn_assign_bulk.grid(row=5, column=1, padx=12, pady=12, sticky="e")

        self._adj_type_changed("Concession")
        self._update_summaries()

    # ---------- MODE CHANGE ----------
    def _mode_changed(self):
        mode = self.mode_var.get()
        self.current_student = None
        self.selected_students = []
        self._row_checkboxes = []

        for w in self.info_box.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.info_box, text="No student selected.", font=("Arial", 14), text_color="#888").pack(pady=18)

        if mode == "single":
            self._layout_single_mode()
            self.adj_frame.grid()
            self.btn_assign_single.grid()
            self.btn_assign_bulk.grid_remove()
        else:
            self._layout_class_mode()
            self.adj_frame.grid_remove()
            self.btn_assign_bulk.grid()
            self.btn_assign_single.grid_remove()

    def _layout_single_mode(self):
        for w in self.search_frame.winfo_children():
            w.grid_forget()
        self.lbl_search_by.grid(row=0, column=0, padx=12, pady=12)
        self.search_type.grid(row=0, column=1, padx=8)
        self.search_entry.grid(row=0, column=2, padx=8)
        self.btn_search.grid(row=0, column=3, padx=12)

    def _layout_class_mode(self):
        for w in self.search_frame.winfo_children():
            w.grid_forget()
        self.lbl_class.grid(row=0, column=0, padx=12, pady=12)
        self.class_combo.grid(row=0, column=1, padx=8)
        self.lbl_section.grid(row=0, column=2, padx=12)
        self.section_combo.grid(row=0, column=3, padx=8)
        self.btn_load_class.grid(row=0, column=4, padx=12)

    # ---------- GET STRUCTURES ----------
    def get_structures(self):
        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute("SELECT name FROM fee_structures ORDER BY name")
            rows = c.fetchall()
            conn.close()
            return [r[0] for r in rows] if rows else ["No Structures"]
        except Exception:
            return ["Error Loading"]

    # ---------- ON STRUCTURE CHANGE ----------
    def _on_structure_changed(self, choice):
        if choice in ("Select Structure", "No Structures", "Error Loading"):
            self.lbl_recurring.configure(text="Recurring (monthly/quarterly/half/annual): 0 / 0 / 0 / 0")
            self.lbl_one_time.configure(text="One-time total: ₹0.00")
            self.lbl_periods.configure(text="1M: ₹0 | 3M: ₹0 | 6M: ₹0 | 1Y: ₹0")
            self.total_fee = 0.0
            return

        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            # get structure id and item sums grouped by frequency
            c.execute("SELECT id FROM fee_structures WHERE name=?", (choice,))
            row = c.fetchone()
            if not row:
                raise Exception("Structure not found")
            struct_id = row[0]

            c.execute("""
                SELECT sl.frequency, fi.code, fi.title, fi.amount
                FROM structure_lines sl
                JOIN fee_items fi ON sl.fee_item_id = fi.id
                WHERE sl.structure_id = ?
            """, (struct_id,))
            rows = c.fetchall()
            conn.close()

            freq_map = {"monthly": 0.0, "quarterly": 0.0, "halfyearly": 0.0, "yearly": 0.0, "one-time": 0.0}
            # but we also keep a list of item rows for possible future use
            item_rows = []
            for freq, code, title, amount in rows:
                item_rows.append((freq, code, title, float(amount)))
                if freq in freq_map:
                    freq_map[freq] += float(amount or 0.0)

            M = freq_map["monthly"]
            Q = freq_map["quarterly"]
            H = freq_map["halfyearly"]
            Y = freq_map["yearly"]
            O = freq_map["one-time"]

            # compute periods
            one_month = M + (Q / 3.0) + (H / 6.0) + (Y / 12.0)
            three_month = M * 3.0 + Q + (H / 2.0) + (Y / 4.0)
            six_month = M * 6.0 + Q * 2.0 + H + (Y / 2.0)
            one_year = M * 12.0 + Q * 4.0 + H * 2.0 + Y

            self.total_fee = one_year

            self.lbl_recurring.configure(text=f"Recurring (M/Q/H/Y): ₹{M:.2f} / ₹{Q:.2f} / ₹{H:.2f} / ₹{Y:.2f}")
            self.lbl_one_time.configure(text=f"One-time total: ₹{O:.2f}")
            self.lbl_periods.configure(text=f"1M: ₹{one_month:.2f} | 3M: ₹{three_month:.2f} | 6M: ₹{six_month:.2f} | 1Y: ₹{one_year:.2f}")

            self._update_summaries()

        except Exception as e:
            messagebox.showerror("DB Error", f"{e}")
            self.lbl_recurring.configure(text="Recurring (monthly/quarterly/half/annual): 0 / 0 / 0 / 0")
            self.lbl_one_time.configure(text="One-time total: ₹0.00")
            self.lbl_periods.configure(text="1M: ₹0 | 3M: ₹0 | 6M: ₹0 | 1Y: ₹0")
            self.total_fee = 0.0

    # ---------- ADJUSTMENT ----------
    def _adj_type_changed(self, choice):
        if choice == "Concession":
            self.subtype_box.configure(values=["Sibling Discount", "Merit Scholarship", "SC/ST Waiver"])
        elif choice == "Deduction":
            self.subtype_box.configure(values=["Late Fee Waiver", "Penalty Reduction"])
        else:
            self.subtype_box.configure(values=["Transport Charge", "Books & Uniform", "Activity Fee"])
        self.subtype_box.set("")

    def _update_summaries(self):
        try:
            adj_amt = float(self.amount_entry.get() or 0)
        except ValueError:
            adj_amt = 0.0

        adj_type = self.adj_type_box.get()
        sign = 1 if adj_type == "Additional Charge" else -1
        net = self.total_fee + sign * adj_amt

        # Append adjustment summary to periods label (keeps main text intact)
        base_text = self.lbl_periods.cget("text").split("    | Adj:")[0]
        self.lbl_periods.configure(text=f"{base_text}    | Adj: ₹{adj_amt:.2f} | Net(yr-equiv): ₹{net:.2f}")

    # ---------- SEARCH STUDENT ----------
    def search_student(self):
        if self.mode_var.get() != "single":
            return

        f = self.search_type.get()
        val = self.search_entry.get().strip()
        if not val:
            messagebox.showwarning("Required", "Enter search value!")
            return

        if f == "Admission No":
            query = "SELECT id, admission_no, name, class, section, phone FROM students WHERE admission_no=?"
            params = (val,)
        elif f == "Name":
            query = "SELECT id, admission_no, name, class, section, phone FROM students WHERE name LIKE ?"
            params = (f"%{val}%",)
        else:
            query = "SELECT id, admission_no, name, class, section, phone FROM students WHERE phone=?"
            params = (val,)

        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute(query, params)
            students = c.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {e}")
            return

        for w in self.info_box.winfo_children():
            w.destroy()

        if not students:
            ctk.CTkLabel(self.info_box, text="Student Not Found!", font=("Arial", 14), text_color="#ff6b6b").pack(pady=18)
            return

        if len(students) == 1:
            self.show_student(students[0])
        else:
            ctk.CTkLabel(self.info_box, text="Select Student", font=("Arial", 14, "bold"), text_color="#ffd93d").pack(pady=10, anchor="w", padx=12)
            for stu in students:
                self.render_row_single_list(stu)

    def render_row_single_list(self, stu):
        row_frame = ctk.CTkFrame(self.info_box, fg_color="#1a1a2e", corner_radius=8)
        row_frame.pack(fill="x", padx=12, pady=6)

        sid, adm, name, cl, sec, ph = stu

        ctk.CTkLabel(row_frame, text=f"{adm} | {name} | Class {cl}-{sec}", font=("Arial", 12), text_color="#ccc").pack(side="left", padx=8, pady=8)

        ctk.CTkButton(row_frame, text="Select", width=80, fg_color="#00b8ff", command=lambda s=stu: self.show_student(s)).pack(side="right", padx=8)

    # ---------- CLASS MODE: LOAD FULL CLASS LIST ----------
    def load_class_students(self):
        if self.mode_var.get() != "class":
            return

        cl = self.class_combo.get()
        sec = self.section_combo.get()

        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute("""
                SELECT id, admission_no, name, class, section, phone
                FROM students WHERE class=? AND section=? ORDER BY admission_no
            """, (cl, sec))
            students = c.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB ERROR", str(e))
            return

        self.selected_students = []
        self._row_checkboxes = []
        for w in self.info_box.winfo_children():
            w.destroy()

        if not students:
            ctk.CTkLabel(self.info_box, text="No student found in this class!", font=("Arial", 14), text_color="#ff6b6b").pack(pady=18)
            return

        ctk.CTkLabel(self.info_box, text=f"Class {cl}-{sec} Students (check to select)", font=("Arial", 14, "bold"), text_color="#ffd93d").pack(pady=10, anchor="w", padx=12)

        for stu in students:
            sid, adm, name, cl, sec, ph = stu
            chk_var = ctk.BooleanVar(value=False)

            def on_toggle(sid=sid, var=chk_var):
                if var.get():
                    if sid not in self.selected_students:
                        self.selected_students.append(sid)
                else:
                    if sid in self.selected_students:
                        self.selected_students.remove(sid)

            row_frame = ctk.CTkFrame(self.info_box, fg_color="#1a1a2e", corner_radius=8)
            row_frame.pack(fill="x", padx=12, pady=4)

            cb = ctk.CTkCheckBox(row_frame, text="", variable=chk_var, command=on_toggle, width=20)
            cb.pack(side="left", padx=6)
            self._row_checkboxes.append((sid, chk_var))

            ctk.CTkLabel(row_frame, text=f"{adm} | {name} | Class {cl}-{sec}", font=("Arial", 12), text_color="#ccc").pack(side="left", padx=8, pady=6)

        controls = ctk.CTkFrame(self.info_box, fg_color="transparent")
        controls.pack(fill="x", padx=12, pady=8)
        ctk.CTkButton(controls, text="Select All", width=100, command=self._select_all).pack(side="left", padx=4)
        ctk.CTkButton(controls, text="Clear All", width=100, command=self._clear_all).pack(side="left", padx=4)

    def _select_all(self):
        self.selected_students = []
        for sid, var in self._row_checkboxes:
            var.set(True)
            if sid not in self.selected_students:
                self.selected_students.append(sid)

    def _clear_all(self):
        for sid, var in self._row_checkboxes:
            var.set(False)
        self.selected_students = []

    # ---------- SHOW SINGLE STUDENT DETAIL ----------
    def show_student(self, stu):
        self.current_student = stu
        for w in self.info_box.winfo_children():
            w.destroy()

        sid, adm, name, cl, sec, ph = stu

        box = ctk.CTkFrame(self.info_box, fg_color="#151521", corner_radius=8)
        box.pack(fill="x", padx=12, pady=12)

        ctk.CTkLabel(box, text=f"Name: {name}", font=("Arial", 14), text_color="#00e4ff").pack(anchor="w", pady=6, padx=12)
        ctk.CTkLabel(box, text=f"Admission No: {adm}", font=("Arial", 12)).pack(anchor="w", pady=2, padx=12)
        ctk.CTkLabel(box, text=f"Class: {cl} - Section: {sec}", font=("Arial", 12)).pack(anchor="w", pady=2, padx=12)
        ctk.CTkLabel(box, text=f"Phone: {ph}", font=("Arial", 12)).pack(anchor="w", pady=2, padx=12)

        # show last assigned structure (if any)
        assigned = self.get_last_assignment(sid)
        if assigned:
            st_name, assigned_on = assigned
            ctk.CTkLabel(box, text=f"Last Assigned: {st_name} (On: {assigned_on})", font=("Arial", 12), text_color="#ffd93d").pack(anchor="w", pady=6, padx=12)

        # update summaries (in case a structure already selected)
        self._update_summaries()

    # ---------- LAST ASSIGNMENT ----------
    def get_last_assignment(self, student_id):
        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute("SELECT structure_name, assigned_on FROM fee_assignments WHERE student_id=? ORDER BY id DESC LIMIT 1", (student_id,))
            r = c.fetchone()
            conn.close()
            return (r[0], r[1]) if r else None
        except Exception:
            return None

    # ---------- HELPER: generate student_fees rows for academic year ----------
    def _generate_student_fees_for_student(self, student_id, structure_name, assign_date_obj):
        """
        Generate student_fees rows for student_id for the given structure_name,
        using academic year start determined from assign_date_obj.
        Duplicate entries (same student_id, code, due_date) are skipped.
        Due date format: 'DD-Mon-YYYY' (e.g., 10-Apr-2025)
        """
        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()

            # get structure id
            c.execute("SELECT id FROM fee_structures WHERE name=?", (structure_name,))
            r = c.fetchone()
            if not r:
                conn.close()
                raise Exception("Structure not found")
            struct_id = r[0]

            # get items with frequency
            c.execute("""
                SELECT fi.code, fi.title, fi.amount, sl.frequency
                FROM structure_lines sl
                JOIN fee_items fi ON sl.fee_item_id = fi.id
                WHERE sl.structure_id = ?
            """, (struct_id,))
            items = c.fetchall()

            # --- NEW GUARD: structure me koi item nahi ---
            if not items:
                conn.close()
                raise Exception(
                    f"No fee items defined for structure '{structure_name}'. "
                    f"Please add items in Fee Structures screen."
                )

            # determine academic year start (April 1)
            ay_start = academic_year_start_from_date(assign_date_obj)
            ...
            # (aage ka pura loop / insert code tumhare wale jaisa hi rehne do)

            # build list of due dates (day = DUE_DAY) for Apr->Mar
            months_list = []
            # months Apr (4) .. Mar (3 next year) => 12 months
            for i in range(12):
                m = 4 + i
                year = ay_start.year
                if m > 12:
                    m = m - 12
                    year = ay_start.year + 1
                months_list.append((year, m))

            # Helper: build due date object for given (year, month) with DUE_DAY (clamp to month-end)
            def make_due(year, month):
                last_day = calendar.monthrange(year, month)[1]
                day = min(DUE_DAY, last_day)
                return date(year, month, day)

            created = 0
            skipped = 0

            for code, title, amount, freq in items:
                amount = float(amount)
                freq = freq.lower()
                if freq == "monthly":
                    # create 12 monthly rows
                    for (y, m) in months_list:
                        dd = make_due(y, m)
                        due_str = fmt_dd_mon_yyyy(dd)
                        # check duplicate
                        c.execute("SELECT id FROM student_fees WHERE student_id=? AND code=? AND due_date=?", (student_id, code, due_str))
                        if c.fetchone():
                            skipped += 1
                            continue
                        c.execute("INSERT INTO student_fees (student_id, code, title, amount, frequency, due_date, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                  (student_id, code, title, amount, "monthly", due_str, "pending", datetime.now().isoformat()))
                        created += 1

                elif freq == "quarterly":
                    # quarters Apr-Jun, Jul-Sep, Oct-Dec, Jan-Mar
                    quarter_months = [(months_list[0]), (months_list[3]), (months_list[6]), (months_list[9])]
                    for y, m in quarter_months:
                        dd = make_due(y, m)
                        due_str = fmt_dd_mon_yyyy(dd)
                        c.execute("SELECT id FROM student_fees WHERE student_id=? AND code=? AND due_date=?", (student_id, code, due_str))
                        if c.fetchone():
                            skipped += 1
                            continue
                        c.execute("INSERT INTO student_fees (student_id, code, title, amount, frequency, due_date, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                  (student_id, code, title, amount, "quarterly", due_str, "pending", datetime.now().isoformat()))
                        created += 1

                elif freq == "halfyearly":
                    # half-year cycles: Apr-Sep (month Apr), Oct-Mar (month Oct)
                    half_months = [(months_list[0]), (months_list[6])]  # Apr, Oct
                    for y, m in half_months:
                        dd = make_due(y, m)
                        due_str = fmt_dd_mon_yyyy(dd)
                        c.execute("SELECT id FROM student_fees WHERE student_id=? AND code=? AND due_date=?", (student_id, code, due_str))
                        if c.fetchone():
                            skipped += 1
                            continue
                        c.execute("INSERT INTO student_fees (student_id, code, title, amount, frequency, due_date, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                                  (student_id, code, title, amount, "halfyearly", due_str, "pending", datetime.now().isoformat()))
                        created += 1

                elif freq == "yearly":
                    # single yearly at Apr
                    y, m = months_list[0]
                    dd = make_due(y, m)
                    due_str = fmt_dd_mon_yyyy(dd)
                    c.execute("SELECT id FROM student_fees WHERE student_id=? AND code=? AND due_date=?", (student_id, code, due_str))
                    if c.fetchone():
                        skipped += 1
                        continue
                    c.execute("INSERT INTO student_fees (student_id, code, title, amount, frequency, due_date, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                              (student_id, code, title, amount, "yearly", due_str, "pending", datetime.now().isoformat()))
                    created += 1

                else:  # one-time
                    # use assign_date_obj with DUE_DAY or actual assign date?
                    # We'll use assign_date_obj but set day to DUE_DAY clamped.
                    dd = assign_date_obj
                    # clamp day
                    last = calendar.monthrange(dd.year, dd.month)[1]
                    day = min(DUE_DAY, last)
                    dd_fixed = date(dd.year, dd.month, day)
                    due_str = fmt_dd_mon_yyyy(dd_fixed)
                    c.execute("SELECT id FROM student_fees WHERE student_id=? AND code=? AND due_date=?", (student_id, code, due_str))
                    if c.fetchone():
                        skipped += 1
                        continue
                    c.execute("INSERT INTO student_fees (student_id, code, title, amount, frequency, due_date, status, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                              (student_id, code, title, amount, "one-time", due_str, "pending", datetime.now().isoformat()))
                    created += 1

            conn.commit()
            conn.close()
            return created, skipped

        except Exception as e:
            try:
                conn.close()
            except:
                pass
            raise

    # ---------- SINGLE ASSIGN ----------
        # ---------- SINGLE ASSIGN ----------
    def assign_single(self):
        if not self.current_student:
            messagebox.showwarning("No Student", "Please select a student first.")
            return

        structure = self.struct_box.get()
        if structure in ("Select Structure", "No Structures", "Error Loading"):
            messagebox.showwarning("Select Structure", "Please select a valid fee structure.")
            return

        assign_date = self.assign_picker.get_date()
        sid = self.current_student[0]

        # ✅ --- GET ADJUSTMENT ---
        try:
            adj_amount = float(self.amount_entry.get() or 0)
        except:
            adj_amount = 0

        adj_type = self.adj_type_box.get()
        subtype = self.subtype_box.get()
        remark = self.remark_entry.get()

        sign = 1 if adj_type == "Additional Charge" else -1
        final_amount = sign * adj_amount

        # save assignment
        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute(
                "INSERT INTO fee_assignments (student_id, structure_name, assigned_on) VALUES (?, ?, ?)",
                (sid, structure, datetime.now().isoformat())
            )
            conn.commit()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save assignment: {e}")
            return

        # generate fees
        try:
            created, skipped = self._generate_student_fees_for_student(sid, structure, assign_date)

            # ✅ SAFE DUE DATE FIX
            last_day = calendar.monthrange(assign_date.year, assign_date.month)[1]
            day = min(DUE_DAY, last_day)
            due_str = fmt_dd_mon_yyyy(date(assign_date.year, assign_date.month, day))

            # ✅ SAVE ADJUSTMENT (WITH DUPLICATE CHECK)
            if adj_amount > 0:
                conn = sqlite3.connect(DB)
                c = conn.cursor()

                c.execute("""
                    SELECT id FROM student_fees 
                    WHERE student_id=? AND code='ADJ' AND due_date=?
                """, (sid, due_str))

                if not c.fetchone():
                    c.execute("""
                        INSERT INTO student_fees 
                        (student_id, code, title, amount, frequency, due_date, status, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        sid,
                        "ADJ",
                        f"{adj_type} ({subtype})",
                        final_amount,
                        "one-time",
                        due_str,
                        "pending",
                        datetime.now().isoformat()
                    ))

                conn.commit()
                conn.close()

            messagebox.showinfo(
                "Assigned",
                f"Structure '{structure}' assigned.\nCreated: {created}. Skipped: {skipped}."
            )
            self.show_student(self.current_student)

        except Exception as e:
            messagebox.showerror("Error", f"Failed generating student fees: {e}")

    # ---------- BULK ASSIGN ----------
    def assign_bulk(self):
        if not self.selected_students:
            messagebox.showwarning("No Students", "Koi bhi student select nahi hai (checkbox se select karo).")
            return

        structure = self.struct_box.get()
        if structure in ("Select Structure", "No Structures", "Error Loading"):
            messagebox.showwarning("Select Structure", "Please select a valid fee structure.")
            return

        assign_date = self.assign_picker.get_date()
        created_total = 0
        skipped_total = 0
        try:
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            for sid in self.selected_students:
                c.execute("INSERT INTO fee_assignments (student_id, structure_name, assigned_on) VALUES (?, ?, ?)",
                          (sid, structure, datetime.now().isoformat()))
            conn.commit()
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save assignment records: {e}")
            return

        # now generate fees per student
        for sid in list(self.selected_students):
            try:
                created, skipped = self._generate_student_fees_for_student(sid, structure, assign_date)
                created_total += created
                skipped_total += skipped
            except Exception as e:
                # continue to next student but log
                print(f"Error generating for {sid}: {e}")

        messagebox.showinfo("Assigned", f"Structure '{structure}' assigned to {len(self.selected_students)} students.\nCreated: {created_total}. Skipped: {skipped_total}.")

