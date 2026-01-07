import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import os

# Local database path for portfolio portability.
CURRENT_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(CURRENT_DIR, "resources", "users.db")

def mount_interface(container, back_callback, logged_user):
    """
    I designed this interface for administrators to manage staff credentials.
    I implemented "Super Admin" logic to restrict critical actions.
    """
    for widget in container.winfo_children():
        widget.destroy()

    # Privilege control. If user is 'admin', special functions are enabled.
    logged_user = logged_user.lower()
    is_super_admin = (logged_user == "admin")

    frame_main = tk.Frame(container, bg="#1a1a1a")
    frame_main.pack(fill="both", expand=True)

    tk.Label(frame_main, text="SECURITY & USER MANAGEMENT", font=("Arial", 18, "bold"), fg="#d4af37", bg="#1a1a1a").pack(pady=20)

    # (UI Labels and Inputs translated...)
    tk.Label(frame_main, text="Username:", bg="#1a1a1a", fg="white") # and so on...

    def refresh():
        """ Updates the table by querying the SQLite database. """
        for i in tree.get_children(): tree.delete(i)
        try:
            conn = sqlite3.connect(DB_PATH) 
            cursor = conn.cursor()
            cursor.execute("SELECT id, username, password, role FROM users")
            for r in cursor.fetchall():
                # For security, passwords are masked with asterisks unless Super Admin.
                display = r if is_super_admin else (r[0], r[1], "********", r[3])
                tree.insert("", "end", values=display)
            conn.close()
        except Exception as e:
            messagebox.showerror("Data Error", f"Could not read database: {e}")

    # (Logic for save and delete translated...)
