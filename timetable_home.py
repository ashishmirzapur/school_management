# ===============================
#   TIMETABLE HOME (SAFE + LARGE SCHOOL READY)
# ===============================

import customtkinter as ctk
import tkinter.messagebox as messagebox

# ===============================
# SAFE IMPORTS
# ===============================

try:
    from timetable import TimeTablePage
except ImportError:
    TimeTablePage = None

try:
    from timetable_edit import EditTimeTable
except ImportError:
    EditTimeTable = None

try:
    from timetable_all import AllTimeTable
except ImportError:
    AllTimeTable = None

try:
    from timetable_database import init_timetable_db
except ImportError:
    init_timetable_db = None


class TimeTableHome(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.build_ui()

    # ===============================
    # SAFE CLEAR CONTENT
    # ===============================
    def clear_content(self):
        for widget in self.winfo_children():
            try:
                widget.pack_forget()
            except:
                try:
                    widget.grid_forget()
                except:
                    pass

    # ===============================
    # MAIN UI
    # ===============================
    def build_ui(self):
        self.clear_content()

        # ---------- HEADER ----------
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=20)

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="Back to Dashboard",
                font=("Arial", 16),
                fg_color="#333355",
                command=self.back_callback
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="TIMETABLE MANAGEMENT",
            font=("Montserrat", 36, "bold"),
            text_color="#38bdf8"
        ).pack(side="left", padx=20)

        # ---------- CARDS GRID ----------
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=40, pady=30)

        cards = [
            ("Add Timetable", self.open_add,
             "Create class / section wise period timetable", "#0ea5e9"),

            ("Edit Timetable", self.open_edit,
             "Modify, replace or delete timetable entries", "#22c55e"),

            ("All Timetables", self.open_all,
             "View all classes timetable & print PDF", "#f59e0b"),

            ("Init Timetable DB", self.init_db,
             "Create / verify timetable database tables", "#ef4444"),
        ]

        for i, (title, cmd, desc, color) in enumerate(cards):
            if i % 2 == 0:
                row = ctk.CTkFrame(grid, fg_color="transparent")
                row.pack(pady=15, fill="x")

            card = ctk.CTkFrame(
                row,
                width=500,
                height=200,
                corner_radius=20,
                fg_color="#1a1a2e",
                border_width=2,
                border_color=color
            )
            card.pack(side="left", padx=30, expand=True, fill="both")
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Montserrat", 28, "bold"),
                text_color=color
            ).pack(pady=(25, 10))

            ctk.CTkLabel(
                card,
                text=desc,
                font=("Arial", 14),
                text_color="#cccccc",
                wraplength=420
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                card,
                text="OPEN",
                width=180,
                height=50,
                fg_color=color,
                hover_color=color,
                font=("Arial", 18, "bold"),
                command=cmd
            ).pack(pady=(0, 25))

    # ===============================
    # PAGE OPEN FUNCTIONS
    # ===============================

    def open_add(self):
        self.clear_content()
        if TimeTablePage:
            TimeTablePage(self, back_callback=self.build_ui).pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "Add Timetable page missing!")

    def open_edit(self):
        self.clear_content()
        if EditTimeTable:
            EditTimeTable(self, back_callback=self.build_ui).pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "Edit Timetable page missing!")

    def open_all(self):
        self.clear_content()
        if AllTimeTable:
            AllTimeTable(self, back_callback=self.build_ui).pack(fill="both", expand=True)
        else:
            messagebox.showinfo("Coming Soon", "All Timetable page missing!")

    # ===============================
    # DB INIT
    # ===============================
    def init_db(self):
        if not init_timetable_db:
            messagebox.showerror("Error", "timetable_database.py not found!")
            return

        try:
            init_timetable_db()
            messagebox.showinfo(
                "Success",
                "Timetable database initialized successfully!"
            )
        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Failed to initialize timetable DB:\n{e}"
            )
