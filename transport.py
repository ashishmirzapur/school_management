# transport.py
import customtkinter as ctk
from tkinter import messagebox

class TransportManagement(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Transport Management")
        self.geometry("900x600")

        ctk.CTkLabel(self, text="TRANSPORT MANAGEMENT", font=("Arial", 24, "bold")).pack(pady=20)

        frame = ctk.CTkFrame(self)
        frame.pack(pady=20, padx=40, fill="both", expand=True)

        ctk.CTkLabel(frame, text="Admission No:").grid(row=0, column=0, padx=10, pady=10)
        self.adm = ctk.CTkEntry(frame)
        self.adm.grid(row=0, column=1, padx=10, pady=10)

        ctk.CTkLabel(frame, text="Route:").grid(row=1, column=0, padx=10, pady=10)
        self.route = ctk.CTkEntry(frame)
        self.route.grid(row=1, column=1, padx=10, pady=10)

        ctk.CTkLabel(frame, text="Pickup Point:").grid(row=2, column=0, padx=10, pady=10)
        self.point = ctk.CTkEntry(frame)
        self.point.grid(row=2, column=1, padx=10, pady=10)

        ctk.CTkLabel(frame, text="Monthly Fee:").grid(row=3, column=0, padx=10, pady=10)
        self.fee = ctk.CTkEntry(frame)
        self.fee.grid(row=3, column=1, padx=10, pady=10)

        ctk.CTkButton(frame, text="Assign Transport", fg_color="#FF9800", command=self.assign).grid(row=4, column=1, pady=20)

    def assign(self):
        messagebox.showinfo("Success", "Transport assigned successfully!")
        self.destroy()