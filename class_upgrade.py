# class_upgrade.py (FINAL – Class + Section wise, OUT hidden, layout fixed)

import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime


class ClassUpgrade(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#0e0f15")

        ctk.CTkLabel(
            self,
            text="CLASS PROMOTION",
            font=("Arial", 28, "bold"),
            text_color="#00e0ff"
        ).pack(pady=20)

        top = ctk.CTkFrame(self, fg_color="#1b1e2b", corner_radius=15)
        top.pack(pady=20, padx=40, fill="x")

        # -------- CLASS + SECTION DROPDOWN (ROW 0) --------
        class_list = ["Nursery", "LKG", "UKG"] + [str(i) for i in range(1, 13)]
        section_list = ["A", "B", "C", "D", "E"]

        ctk.CTkLabel(top, text="From Class:", text_color="white").grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )
        self.from_class = ctk.CTkComboBox(top, values=class_list, width=150)
        self.from_class.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(top, text="From Section:", text_color="white").grid(
            row=0, column=2, padx=10, pady=10, sticky="w"
        )
        self.from_section = ctk.CTkComboBox(top, values=section_list, width=80)
        self.from_section.grid(row=0, column=3, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(top, text="To Class:", text_color="white").grid(
            row=0, column=4, padx=10, pady=10, sticky="w"
        )
        self.to_class = ctk.CTkComboBox(top, values=class_list, width=150)
        self.to_class.grid(row=0, column=5, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(top, text="To Section:", text_color="white").grid(
            row=0, column=6, padx=10, pady=10, sticky="w"
        )
        self.to_section = ctk.CTkComboBox(top, values=section_list, width=80)
        self.to_section.grid(row=0, column=7, padx=10, pady=10, sticky="w")

        # -------- BUTTONS (ROW 1) --------
        ctk.CTkButton(
            top,
            text="Load Students",
            fg_color="#2196F3",
            hover_color="#0d6efd",
            command=self.load,
            width=150,
        ).grid(row=1, column=0, columnspan=4, padx=10, pady=(0, 10), sticky="w")

        ctk.CTkButton(
            top,
            text="PROMOTE",
            fg_color="#FF5722",
            hover_color="#e64816",
            command=self.promote,
            width=150,
        ).grid(row=1, column=4, columnspan=4, padx=10, pady=(0, 10), sticky="w")

        # -------- TABLE --------
        self.tree = ttk.Treeview(
            self,
            columns=("select", "ID", "Adm No", "Name", "Class", "Section"),
            show="headings",
            height=18,
        )

        headings = ["Select", "ID", "Admission No", "Name", "Class", "Section"]
        for col, text in zip(self.tree["columns"], headings):
            self.tree.heading(col, text=text)

        self.tree.column("select", width=80, anchor="center")
        self.tree.column("ID", width=60)
        self.tree.column("Adm No", width=150)
        self.tree.column("Name", width=230)
        self.tree.column("Class", width=100)
        self.tree.column("Section", width=80)

        self.tree.pack(fill="both", expand=True, padx=40, pady=20)

        # ---- ROW COLOR TAGS ----
        self.tree.tag_configure("selected_row", background="#2ECC71", foreground="black")
        self.tree.tag_configure("normal_row", background="white", foreground="black")

        self.tree.bind("<Button-1>", self.on_click)

    # -------- SELECTION CLICK EVENT --------
    def on_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return

        column = self.tree.identify_column(event.x)
        if column != "#1":  # only first column clickable
            return

        item = self.tree.identify_row(event.y)
        if not item:
            return

        values = list(self.tree.item(item, "values"))

        if values[0] == "":
            values[0] = "✔"
            self.tree.item(item, values=values, tags=("selected_row",))
        else:
            values[0] = ""
            self.tree.item(item, values=values, tags=("normal_row",))

    # -------- LOAD STUDENTS (CLASS + SECTION, OUT HIDDEN) --------
    def load(self):
        cls = self.from_class.get().strip()
        sec = self.from_section.get().strip()

        if not cls or not sec:
            messagebox.showwarning("Input", "From Class aur Section select karo!")
            return

        for i in self.tree.get_children():
            self.tree.delete(i)

        conn = sqlite3.connect("students.db")
        c = conn.cursor()

        c.execute(
            """
            SELECT id, admission_no, name, class, section
            FROM students
            WHERE class = ?
              AND section = ?
              AND (status IS NULL OR UPPER(status) <> 'OUT')
            ORDER BY name
            """,
            (cls, sec),
        )
        rows = c.fetchall()
        conn.close()

        if not rows:
            messagebox.showinfo("Info", "Is class-section me koi student nahi mila.")
            return

        for sid, adm, name, cur_cls, cur_sec in rows:
            self.tree.insert(
                "",
                "end",
                values=("", sid, adm, name, cur_cls, cur_sec),
                tags=("normal_row",),
            )

    # -------- PROMOTE SELECTED ONLY --------
    def promote(self):
        old_cls = self.from_class.get().strip()
        old_sec = self.from_section.get().strip()
        new_cls = self.to_class.get().strip()
        new_sec = self.to_section.get().strip()

        if not old_cls or not old_sec or not new_cls or not new_sec:
            messagebox.showerror("Error", "From / To Class + Section sab select karo!")
            return

        conn = sqlite3.connect("students.db")
        c = conn.cursor()
        count = 0

        for item in self.tree.get_children():
            tick, sid, adm, name, cur_cls, cur_sec = self.tree.item(item)["values"]

            if tick == "✔":
                c.execute(
                    "UPDATE students SET class=?, section=? WHERE id=?",
                    (new_cls, new_sec, sid),
                )
                c.execute(
                    "INSERT INTO class_history "
                    "(student_id, old_class, new_class, promotion_date) "
                    "VALUES (?,?,?,?)",
                    (
                        sid,
                        f"{old_cls}-{old_sec}",
                        f"{new_cls}-{new_sec}",
                        datetime.now().strftime("%Y-%m-%d"),
                    ),
                )
                count += 1

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            f"{count} students promoted to {new_cls}-{new_sec} successfully.",
        )
        self.load()
