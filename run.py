# ======================================================
# 🚀 SCHOOL PRO – FINAL PRODUCTION RUN FILE (STABLE)
# ======================================================

import sys
import os
import customtkinter as ctk
# ======================================================
# 🔒 FIX: PATH FOR PYINSTALLER (.exe)
# ======================================================
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 🔥 IMPORTANT (append नहीं, insert)
sys.path.insert(0, BASE_DIR)

# ======================================================
# 🔒 GPU FIX (CustomTkinter)
# ======================================================
os.environ["CTK_DISABLE_GPU"] = "1"

# ======================================================
# 📦 IMPORTS (SAFE)
# ======================================================
import customtkinter as ctk
import tkinter.messagebox as msg

try:
    from database import init_db
    from fees_database import init_fees_db
    from account_database import init_account_database
    from login import LoginApp
except Exception as e:
    msg.showerror("Startup Error", f"Import Error:\n{e}")
    sys.exit()

# ======================================================
# 🔒 DPI & ANIMATION FIX
# ======================================================
ctk.deactivate_automatic_dpi_awareness()
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)

def _no_animation(*args, **kwargs):
    return

ctk.CTkButton._animate = _no_animation
ctk.CTkButton._do_animation = False

# ======================================================
# 🗄 DATABASE INIT
# ======================================================
try:
    init_db()
    init_fees_db()
    init_account_database()
    print("✅ Database initialized successfully")
except Exception as e:
    msg.showerror("Database Error", str(e))
    sys.exit()

# ======================================================
# 🎨 THEME
# ======================================================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ======================================================
# 🚀 MAIN APP
# ======================================================
def start_app():
    root = ctk.CTk()

    # ---------- WINDOW ----------
    root.title("School Pro – Management System")
    root.geometry("1200x720")
    root.minsize(1000, 650)

    # Fullscreen smooth
    root.after(100, lambda: root.state("zoomed"))

    # Layout fix
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)

    # ---------- LOAD LOGIN ----------
    try:
        LoginApp(root)
    except Exception as e:
        msg.showerror("App Error", str(e))
        sys.exit()

    # ---------- SAFE EXIT ----------
    def safe_exit():
        try:
            root.after_cancel("all")
        except:
            pass
        root.destroy()
        sys.exit(0)

    root.protocol("WM_DELETE_WINDOW", safe_exit)

    root.mainloop()

# ======================================================
# ▶ ENTRY POINT
# ======================================================
if __name__ == "__main__":
    start_app()