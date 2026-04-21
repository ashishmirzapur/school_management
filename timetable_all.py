# timetable_all.py
# FINAL → Dashboard + Scroll + PDF (Tight Header, Logo Left)

import customtkinter as ctk
from tkinter import ttk
import sqlite3, tempfile, os, webbrowser, sys
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

DB = "students.db"

# ---------- RESOURCE PATH ----------
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class AllTimeTable(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.pack(fill="both", expand=True)

        self.back_callback = back_callback
        self.build_ui()
        self.load_classes()

    def get_conn(self):
        return sqlite3.connect(DB)

    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)

        if self.back_callback:
            ctk.CTkButton(header, text="← Back", width=120,
                          command=self.back_callback).pack(side="left")

        ctk.CTkLabel(
            header,
            text="📚 ALL CLASS TIME TABLE",
            font=("Arial", 28, "bold"),
            text_color="#38bdf8"
        ).pack(side="left", padx=20)

        table_frame = ctk.CTkFrame(self, fg_color="#020617")
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)

        cols = ("Class", "Section")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")

        self.tree.heading("Class", text="Class")
        self.tree.heading("Section", text="Section")

        self.tree.column("Class", width=200)
        self.tree.column("Section", width=200)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.open_full_view)

    def load_classes(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = self.get_conn()
        cur = conn.cursor()
        cur.execute("""
            SELECT DISTINCT class, section
            FROM timetable
            ORDER BY class, section
        """)
        for row in cur.fetchall():
            self.tree.insert("", "end", values=row)
        conn.close()

    def open_full_view(self, event):
        item = self.tree.focus()
        if not item:
            return

        cls, sec = self.tree.item(item)["values"]

        for widget in self.winfo_children():
            widget.destroy()

        FullTimeTableView(self, cls, sec, back_callback=self.reload_view)

    def reload_view(self):
        for widget in self.winfo_children():
            widget.destroy()
        self.build_ui()
        self.load_classes()


# ================= FULL VIEW =================
class FullTimeTableView(ctk.CTkFrame):
    def __init__(self, parent, cls, sec, back_callback):
        super().__init__(parent, fg_color="#0f0f1f")
        self.pack(fill="both", expand=True)

        self.cls = cls
        self.sec = sec
        self.back_callback = back_callback

        self.build_ui()
        self.load_timetable()

    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=15)

        ctk.CTkButton(header, text="← Back", width=120,
                      command=self.back_callback).pack(side="left")

        ctk.CTkLabel(
            header,
            text=f"📅 Class {self.cls} - Section {self.sec}",
            font=("Arial", 26, "bold"),
            text_color="#22d3ee"
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            header,
            text="🖨️ Print PDF",
            fg_color="#0ea5e9",
            width=160,
            command=self.print_pdf
        ).pack(side="right")

        # ---------- SCROLL ----------
        container = ctk.CTkFrame(self, fg_color="#020617")
        container.pack(fill="both", expand=True, padx=30, pady=20)

        self.canvas = ctk.CTkCanvas(container, bg="#020617", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        v_scroll = ctk.CTkScrollbar(container, orientation="vertical", command=self.canvas.yview)
        v_scroll.pack(side="right", fill="y")

        h_scroll = ctk.CTkScrollbar(self, orientation="horizontal", command=self.canvas.xview)
        h_scroll.pack(fill="x")

        self.canvas.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.table_frame = ctk.CTkFrame(self.canvas, fg_color="#020617")
        self.canvas.create_window((0, 0), window=self.table_frame, anchor="nw")

        self.table_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units")
        )

    def load_timetable(self):
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("""
            SELECT day, period, subject
            FROM timetable
            WHERE class=? AND section=?
        """, (self.cls, self.sec))
        rows = cur.fetchall()
        conn.close()

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        periods = [f"Period {i}" for i in range(1, 9)]

        grid = [["Day"] + periods]

        for d in days:
            row = [d]
            for p in periods:
                sub = next((r[2] for r in rows if r[0] == d and r[1] == p), "")
                row.append(sub)
            grid.append(row)

        for r, row in enumerate(grid):
            for c, val in enumerate(row):
                lbl = ctk.CTkLabel(
                    self.table_frame,
                    text=val,
                    width=140 if c else 120,
                    height=40,
                    font=("Arial", 13, "bold" if r == 0 or c == 0 else "normal"),
                    fg_color="#1e293b" if r == 0 else "#020617",
                    text_color="white",
                    corner_radius=6
                )
                lbl.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

    # ================= PDF =================
    def print_pdf(self):
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("""
            SELECT day, period, subject
            FROM timetable
            WHERE class=? AND section=?
        """, (self.cls, self.sec))
        rows = cur.fetchall()
        conn.close()

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        periods = [f"Period {i}" for i in range(1, 9)]

        grid = [["Day"] + periods]
        for d in days:
            row = [d]
            for p in periods:
                sub = next((r[2] for r in rows if r[0] == d and r[1] == p), "")
                row.append(sub)
            grid.append(row)

        path = os.path.join(tempfile.gettempdir(),
                            f"TimeTable_Class_{self.cls}_Sec_{self.sec}.pdf")

        # 🔥 TIGHT MARGINS
        doc = SimpleDocTemplate(
            path,
            pagesize=A4,
            topMargin=8,
            bottomMargin=20,
            leftMargin=30,
            rightMargin=30
        )

        styles = getSampleStyleSheet()
        LOGO_PATH = resource_path("src/logo.png")

        elements = []

        # ---------- HEADER STYLE ----------
        school_style = ParagraphStyle(
            name="SchoolStyle",
            alignment=1,
            fontSize=11,
            leading=14
        )

        school_text = """
<b>R.V.S. PUBLIC SCHOOL</b><br/>
<i>(Co-ed. School, Affiliated to UP Board)</i><br/>
Azadnagar, Jalalabad, Shahjahanpur (U.P.)<br/>
Phone: 9026434888, 9451105777
"""

        if os.path.exists(LOGO_PATH):
            logo = Image(LOGO_PATH, width=60, height=60)
        else:
            logo = ""

        header = Table([[logo, Paragraph(school_text, school_style)]],
                       colWidths=[65, 430])

        header.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))

        elements.append(header)
        elements.append(Spacer(1, 5))

        # line
        elements.append(Table([[""]], colWidths=[500], rowHeights=[1],
            style=[("BACKGROUND", (0, 0), (-1, -1), colors.black)]))
        elements.append(Spacer(1, 8))

        elements.append(Paragraph(
            f"<b>Class {self.cls} - Section {self.sec} Time Table</b>",
            styles["Heading2"]
        ))

        elements.append(Spacer(1, 10))

        table = Table(grid, repeatRows=1)

        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ]))

        elements.append(table)

        doc.build(elements)
        webbrowser.open(path)