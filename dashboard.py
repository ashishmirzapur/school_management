# dashboard.py → FINAL FIXED (OUT STUDENTS EXCLUDED + SAFE SCROLL)

import customtkinter as ctk
import sqlite3
from datetime import datetime


class Dashboard(ctk.CTkFrame):
    def __init__(self, parent, role="Admin", user="User"):
        super().__init__(parent)

        self.role = role
        self.user = user
        self.configure(fg_color="#0f0f1f")

        # ========== SCROLLABLE FRAME ==========
        self.canvas = ctk.CTkCanvas(self, bg="#0f0f1f", highlightthickness=0)
        self.scrollbar = ctk.CTkScrollbar(
            self, orientation="vertical", command=self.canvas.yview
        )
        self.scrollable_frame = ctk.CTkFrame(self.canvas, fg_color="#0f0f1f")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            ),
        )

        self.canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Mouse wheel (safe)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)

        self.show_dashboard()

    def _on_mousewheel(self, event):
        if not self.canvas.winfo_exists():
            return
        try:
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "unit")
            elif event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "unit")
        except Exception:
            pass

    # ========== SAFE QUERY ==========
    def safe_query(self, query, params=()):
        try:
            conn = sqlite3.connect("students.db")
            c = conn.cursor()
            c.execute(query, params)
            result = c.fetchone()[0]
            conn.close()
            return result or 0
        except Exception:
            return 0

    def safe_query_list(self, query, params=()):
        try:
            conn = sqlite3.connect("students.db")
            c = conn.cursor()
            c.execute(query, params)
            rows = c.fetchall()
            conn.close()
            return rows
        except Exception:
            return []

    # ========== DASHBOARD UI ==========
    def show_dashboard(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # HEADER
        header = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        header.pack(pady=25, padx=50, fill="x")

        ctk.CTkLabel(
            header,
            text="R.V.S. Public School",
            font=("Montserrat", 40, "bold"),
            text_color="#00d4ff",
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text=f"Welcome, {self.user.title()}",
            font=("Arial", 26),
            text_color="#00ff88",
        ).pack(side="left", padx=40)

        ctk.CTkLabel(
            header,
            text=self.role.upper(),
            font=("Arial", 18, "bold"),
            text_color="white",
            fg_color="#333355",
            corner_radius=30,
            padx=35,
            pady=12,
        ).pack(side="right")

        ctk.CTkLabel(
            self.scrollable_frame,
            text=datetime.now().strftime("%A, %d %B %Y • %I:%M %p"),
            font=("Arial", 20),
            text_color="#bbbbbb",
        ).pack(pady=(0, 25))

        # DATA (OUT students excluded)
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m") + "%"

        total = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE status='Active'"
        )
        today_adm = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE admission_date=? AND status='Active'",
            (today,),
        )
        month_adm = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE admission_date LIKE ? AND status='Active'",
            (month,),
        )
        classes = len(
            self.safe_query_list(
                "SELECT DISTINCT class FROM students "
                "WHERE status='Active' AND trim(class)!=''"
            )
        )
        boys = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE lower(gender)='male' AND status='Active'"
        )
        girls = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE lower(gender)='female' AND status='Active'"
        )
        general = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE lower(category)='general' AND status='Active'"
        )
        reserved = self.safe_query(
            "SELECT COUNT(*) FROM students WHERE lower(category) IN ('obc','sc','st') AND status='Active'"
        )

        main = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        main.pack(pady=20, padx=70, fill="both", expand=True)

        row1 = ctk.CTkFrame(main, fg_color="transparent")
        row1.pack(fill="x", pady=15)
        for i in range(4):
            row1.grid_columnconfigure(i, weight=1)

        self.premium_card(row1, "Total Students", total, "#1e40af", "👤", 0)
        self.premium_card(row1, "Today's Admissions", today_adm, "#7c3aed", "🆕", 1)
        self.premium_card(row1, "This Month", month_adm, "#ea580c", "📅", 2)
        self.premium_card(row1, "Active Classes", classes, "#0891b2", "🏫", 3)

        row2 = ctk.CTkFrame(main, fg_color="transparent")
        row2.pack(fill="x", pady=15)
        for i in range(4):
            row2.grid_columnconfigure(i, weight=1)

        self.premium_card(row2, "Boys", boys, "#2563eb", "👦", 0)
        self.premium_card(row2, "Girls", girls, "#ec4899", "👧", 1)
        self.premium_card(row2, "General Category", general, "#06b6d4", "📊", 2)
        self.premium_card(row2, "Reserved Category", reserved, "#dc2626", "🎓", 3)

        ctk.CTkLabel(
            self.scrollable_frame,
            text="Real-time • Auto Refresh Every 30s • OUT Students Excluded",
            font=("Arial", 16),
            text_color="#777777",
        ).pack(pady=40)

        self.after(30000, self.show_dashboard)

    # ========== PREMIUM CARD ==========
    def premium_card(self, parent, title, value, color, icon, column):
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=28, height=150)
        card.grid(row=0, column=column, padx=12, pady=10, sticky="nsew")
        card.pack_propagate(False)

        def enter(e):
            card.configure(fg_color=self.darken(color, 15))

        def leave(e):
            card.configure(fg_color=color)

        card.bind("<Enter>", enter)
        card.bind("<Leave>", leave)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(expand=True, fill="both", padx=26, pady=22)

        top = ctk.CTkFrame(inner, fg_color="transparent")
        top.pack(anchor="w", pady=(0, 6))

        ctk.CTkLabel(top, text=icon, font=("Segoe UI Emoji", 40)).pack(
            side="left", padx=(0, 18)
        )
        ctk.CTkLabel(
            top, text=str(value), font=("Montserrat", 52, "bold"), text_color="white"
        ).pack(side="left")

        ctk.CTkLabel(
            inner, text=title, font=("Arial", 15, "bold"), text_color="white"
        ).pack(anchor="w")

    # ========== COLOR UTILS ==========
    def darken(self, hex_color, percent):
        hex_color = hex_color.lstrip("#")
        r, g, b = [int(hex_color[i:i+2], 16) for i in (0, 2, 4)]
        r = max(0, int(r * (1 - percent / 100)))
        g = max(0, int(g * (1 - percent / 100)))
        b = max(0, int(b * (1 - percent / 100)))
        return f"#{r:02x}{g:02x}{b:02x}"
