# ===============================
#   STUDENT HOME (FINAL FIXED)
# ===============================

import customtkinter as ctk
from admission import AdmissionForm
from student_list import StudentList
from out_student import OutStudentPage
from class_upgrade import ClassUpgrade


class StudentHome(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.build_ui()

    # ===============================
    # SAFE CLEAR CONTENT (NO DESTROY)
    # ===============================
    def clear_content(self):
        for widget in self.winfo_children():
            try:
                widget.pack_forget()      # safe remove
            except:
                try:
                    widget.grid_forget()  # safe remove (grid layout)
                except:
                    pass

    # ===============================
    # MAIN UI
    # ===============================
    def build_ui(self):
        self.clear_content()

        # Header
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.pack(fill='x', padx=30, pady=20)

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
            text='STUDENT MANAGEMENT',
            font=('Montserrat', 36, 'bold'),
            text_color='#00d4ff'
        ).pack(side='left', padx=20)

        # Cards Grid
        grid = ctk.CTkFrame(self, fg_color='transparent')
        grid.pack(fill='both', expand=True, padx=40, pady=30)

        cards = [
            ("New Admission", self.open_admission,
             "Register new student with photo & details", "#00d4ff"),

            ("Student List", self.open_list,
             "View, search, edit, delete & export students", "#00ff88"),

            ("Out Students", self.open_out,
             "Mark student as Left / TC Issued", "#ff6b6b"),

            ("Class Promotion", self.open_promotion,
             "Promote students to next class", "#ff9800"),
        ]

        for i, (title, cmd, desc, color) in enumerate(cards):
            if i % 2 == 0:
                row_frame = ctk.CTkFrame(grid, fg_color='transparent')
                row_frame.pack(pady=15, fill='x')

            card = ctk.CTkFrame(
                row_frame,
                width=500,
                height=200,
                corner_radius=20,
                fg_color="#1a1a2e",
                border_width=2,
                border_color=color
            )
            card.pack(side='left', padx=30, expand=True, fill='both')
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=('Montserrat', 28, 'bold'),
                text_color=color
            ).pack(pady=(25, 10))

            ctk.CTkLabel(
                card,
                text=desc,
                font=('Arial', 14),
                text_color='#cccccc',
                wraplength=420
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                card,
                text="OPEN",
                width=180,
                height=50,
                fg_color=color,
                hover_color=color,
                font=('Arial', 18, 'bold'),
                command=cmd
            ).pack(pady=(0, 25))

    # ===============================
    # PAGE OPEN FUNCTIONS
    # ===============================

    def open_admission(self):
        self.clear_content()
        admission_page = AdmissionForm(self, back_callback=self.build_ui)
        admission_page.pack(fill="both", expand=True)

    def open_list(self):
        self.clear_content()
        StudentList(
            self,
            open_profile_callback=self.open_profile,
            open_edit_callback=self.open_edit,
            back_callback=self.build_ui
        ).pack(fill="both", expand=True)

    def open_out(self):
        self.clear_content()
        OutStudentPage(self, back_callback=self.build_ui).pack(fill="both", expand=True)

    def open_promotion(self):
        self.clear_content()
        ClassUpgrade(self).pack(fill="both", expand=True)

    # ===============================
    # PROFILE / EDIT OPEN FUNCTIONS
    # ===============================
    def open_profile(self, student_id):
        try:
            from student_profile import StudentProfile
            self.clear_content()
            StudentProfile(
                self, student_id, back_callback=self.open_list
            ).pack(fill="both", expand=True)

        except ImportError:
            ctk.messagebox.showinfo("Coming Soon", f"Profile View - ID: {student_id}")

    def open_edit(self, student_id):
        try:
            from edit_student import EditStudentForm
            self.clear_content()
            EditStudentForm(
                self, student_id, back_callback=self.open_list
            ).pack(fill="both", expand=True)

        except ImportError:
            ctk.messagebox.showinfo("Coming Soon", f"Edit Student - ID: {student_id}")
