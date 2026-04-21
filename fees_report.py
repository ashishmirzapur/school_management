import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from datetime import datetime
import pandas as pd
import os

DB = 'students.db'

class FeesReport(ctk.CTkFrame):
    def __init__(self, parent, back_callback=None):
        super().__init__(parent, fg_color='#0f0f1f')
        self.back_callback = back_callback
        self.build_ui()

    def build_ui(self):
        header = ctk.CTkFrame(self, fg_color='transparent')
        header.pack(fill='x', padx=20, pady=15)
        ctk.CTkButton(header, text='Back', command=self.back).pack(side='left')
        ctk.CTkLabel(header, text='FEE REPORTS', font=('Montserrat', 30, 'bold'),
                      text_color='#00e4ff').pack(side='left', padx=20)

        btn_frame = ctk.CTkFrame(self, fg_color='transparent')
        btn_frame.pack(pady=20)

        ctk.CTkButton(btn_frame, text="TODAY'S COLLECTION", width=250, height=60,
                       fg_color="#00b8ff", font=("Arial", 18, "bold"),
                       command=self.daily_collection).pack(side='left', padx=20)

        ctk.CTkButton(btn_frame, text="DEFAULTER LIST", width=250, height=60,
                       fg_color="#ff6b6b", font=("Arial", 18, "bold"),
                       command=self.defaulter_list).pack(side='left', padx=20)

        ctk.CTkButton(btn_frame, text="MONTHLY SUMMARY", width=250, height=60,
                       fg_color="#9c27b0", font=("Arial", 18, "bold"),
                       command=self.monthly_summary).pack(side='left', padx=20)

        ctk.CTkButton(btn_frame, text="EXPORT CSV", width=150, height=60,
                       fg_color="#27c557", font=("Arial", 18, "bold"),
                       command=self.export_current).pack(side='right', padx=20)

        self.output = ctk.CTkTextbox(self, width=1000, height=500, font=("Consolas", 14))
        self.output.pack(padx=30, pady=20, fill='both', expand=True)

        self.current_data = None

    def back(self):
        if self.back_callback:
            self.back_callback()

    def daily_collection(self):
        today = datetime.now().strftime('%Y-%m-%d')
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("""
            SELECT s.name, p.amount, p.mode, p.reference, p.paid_on 
            FROM payments p 
            JOIN students s ON p.student_id = s.id 
            WHERE DATE(p.paid_on)=?
            ORDER BY p.paid_on
        """, (today,))
        payments = c.fetchall()
        total = sum(row[1] for row in payments)
        conn.close()

        self.current_data = [
            {
                "student": row[0],
                "amount": row[1],
                "mode": row[2],
                "reference": row[3],
                "paid_on": row[4]
            }
            for row in payments
        ]

        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"{'='*60}\n")
        self.output.insert('end', f"   TODAY'S COLLECTION REPORT\n")
        self.output.insert('end', f"   Date: {today}\n")
        self.output.insert('end', f"{'='*60}\n\n")

        if not payments:
            self.output.insert('end', "No collections today.\n")
        else:
            self.output.insert('end', f"{'Student':<20} {'Amount':<10} {'Mode':<10} {'Ref':<15} {'Date':<15}\n")
            self.output.insert('end', f"{'-'*70}\n")
            for name, amt, mode, ref, date in payments:
                self.output.insert('end', f"{name[:19]:<20} ₹{amt:<9.2f} {mode:<9} {ref[:14]:<15} {date}\n")

        self.output.insert('end', f"\n{'='*60}\n")
        self.output.insert('end', f"Total Collection Today: ₹ {total:,.2f}\n")
        self.output.insert('end', f"{'='*60}\n")

    def defaulter_list(self):
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute("""
            SELECT s.admission_no, s.name, s.class, sf.title, sf.amount, sf.due_date, 
                   (julianday('now') - julianday(sf.due_date)) as days_overdue
            FROM student_fees sf 
            JOIN students s ON sf.student_id = s.id 
            WHERE sf.status = 'pending' AND sf.due_date < date('now')
            ORDER BY days_overdue DESC
        """)
        rows = c.fetchall()
        conn.close()

        self.current_data = [
            {
                "admission_no": r[0],
                "name": r[1],
                "class": r[2],
                "fee_title": r[3],
                "amount": r[4],
                "due_date": r[5],
                "days_overdue": r[6]
            }
            for r in rows
        ]

        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"{'='*90}\n")
        self.output.insert('end', f"   DEFAULTER LIST (Overdue: {len(rows)} students)\n")
        self.output.insert('end', f"{'='*90}\n\n")

        if not rows:
            self.output.insert('end', "Hurray! No defaulters today!\n")
        else:
            self.output.insert('end', f"{'Adm No':<12} {'Name':<20} {'Class':<8} {'Fee':<25} {'Amount':<10} {'Due Date':<12} {'Days Overdue':<12}\n")
            self.output.insert('end', f"{'-'*110}\n")
            for row in rows:
                adm, name, cls, title, amt, due, overdue = row
                self.output.insert('end', f"{adm:<12} {name[:19]:<20} {cls:<8} {title[:24]:<25} ₹{amt:<9.2f} {due:<12} {overdue} days\n")

    def monthly_summary(self):
        month = datetime.now().strftime('%Y-%m')
        conn = sqlite3.connect(DB)
        df = pd.read_sql_query("""
            SELECT strftime('%Y-%m-%d', paid_on) as date, SUM(amount) as daily_total
            FROM payments 
            WHERE strftime('%Y-%m', paid_on)=?
            GROUP BY strftime('%Y-%m-%d', paid_on)
            ORDER BY date
        """, conn, params=(month,))
        conn.close()

        total = df['daily_total'].sum() if not df.empty else 0
        self.current_data = df.to_dict('records')

        self.output.delete('1.0', 'end')
        self.output.insert('1.0', f"{'='*60}\n")
        self.output.insert('end', f"   MONTHLY COLLECTION SUMMARY ({month})\n")
        self.output.insert('end', f"{'='*60}\n\n")

        if df.empty:
            self.output.insert('end', "No collections this month.\n")
        else:
            self.output.insert('end', f"{'Date':<12} {'Daily Total':<15}\n")
            self.output.insert('end', f"{'-'*27}\n")
            for _, row in df.iterrows():
                self.output.insert('end', f"{row['date']:<12} ₹{row['daily_total']:<14.2f}\n")

        self.output.insert('end', f"\n{'='*60}\n")
        self.output.insert('end', f"Grand Total: ₹ {total:,.2f}\n")
        self.output.insert('end', f"{'='*60}\n")

    def export_current(self):
        if not self.current_data:
            messagebox.showwarning("No Data", "Generate a report first!")
            return
        try:
            folder = "reports_csv"
            os.makedirs(folder, exist_ok=True)

            df = pd.DataFrame(self.current_data)
            filename = f"{folder}/fee_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(filename, index=False)

            messagebox.showinfo("Exported", f"Report saved as {filename}")

        except Exception as e:
            messagebox.showerror("Export Error", str(e))