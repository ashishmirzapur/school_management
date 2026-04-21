import customtkinter as ctk

from exam_setup import ExamSetupPage
from subject_setup import SubjectSetupPage      # ✅ NEW
from marks_entry import MarksEntryPage
from result_processing import ResultProcessingPage
from report_card import ReportCardPage


class ExamHome(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color="#0f0f1f")
        self.back_callback = back_callback
        self.build_ui()

    def clear_content(self):
        for w in self.winfo_children():
            w.destroy()

    def build_ui(self):
        self.clear_content()

        # ---------- HEADER ----------
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=20)

        if self.back_callback:
            ctk.CTkButton(
                header,
                text="Back to Dashboard",
                fg_color="#333355",
                font=("Arial", 16),
                command=self.back_callback,
            ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="EXAM & RESULT MANAGEMENT",
            font=("Montserrat", 36, "bold"),
            text_color="#00d4ff",
        ).pack(side="left", padx=20)

        # ---------- SCROLL ----------
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=40, pady=20)

        cards = [
            (
                "Exam Setup",
                self.open_exam_setup,
                "Create exams & academic years",
                "#00d4ff",
            ),
            (
                "Subject Setup",
                self.open_subject_setup,   # ✅ NEW
                "Add subjects with max & pass marks",
                "#38bdf8",
            ),
            (
                "Marks Entry",
                self.open_marks_entry,
                "Student wise marks entry",
                "#00ff88",
            ),
            (
                "Result Processing",
                self.open_result_processing,
                "Calculate result, percentage & pass/fail",
                "#ffd700",
            ),
            (
                "Report Cards",
                self.open_report_cards,
                "Generate & print report cards",
                "#ff6f00",
            ),
        ]

        row = None
        for i, (title, cmd, desc, color) in enumerate(cards):
            if i % 2 == 0:
                row = ctk.CTkFrame(scroll, fg_color="transparent")
                row.pack(fill="x", pady=15)

            card = ctk.CTkFrame(
                row,
                width=500,
                height=180,
                corner_radius=20,
                fg_color="#1a1a2e",
                border_width=2,
                border_color=color,
            )
            card.pack(side="left", padx=30, expand=True, fill="both")
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Montserrat", 28, "bold"),
                text_color=color,
            ).pack(pady=(25, 10))

            ctk.CTkLabel(
                card,
                text=desc,
                font=("Arial", 14),
                text_color="#cccccc",
                wraplength=420,
            ).pack(pady=(0, 20))

            ctk.CTkButton(
                card,
                text="OPEN",
                width=180,
                height=50,
                fg_color=color,
                hover_color=color,
                font=("Arial", 18, "bold"),
                command=cmd,
            ).pack()

    # ---------- OPEN PAGES ----------
    def open_exam_setup(self):
        self._open_page(ExamSetupPage)

    def open_subject_setup(self):     # ✅ NEW
        self._open_page(SubjectSetupPage)

    def open_marks_entry(self):
        self._open_page(MarksEntryPage)

    def open_result_processing(self):
        self._open_page(ResultProcessingPage)

    def open_report_cards(self):
        self._open_page(ReportCardPage)

    def _open_page(self, Page):
        self.clear_content()
        page = Page(self, back_callback=self.build_ui)
        page.pack(fill="both", expand=True)
