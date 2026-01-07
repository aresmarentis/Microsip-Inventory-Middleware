import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import config_ms

# I defined local files to handle personnel lists independently from the ERP.
WORKERS_FILE = "workers_list.csv"

def show_temp_message(root, message):
    """ I created this function for quick visual feedback without interrupting the user workflow. """
    top = tk.Toplevel(root)
    top.overrideredirect(True)
    x = root.winfo_x() + (root.winfo_width() // 2) - 100
    y = root.winfo_y() + (root.winfo_height() // 2) - 30
    top.geometry(f"250x60+{x}+{y}")
    top.configure(bg="#005500") 
    label = tk.Label(top, text=message, fg="white", bg="#005500", font=("Arial", 12, "bold"))
    label.pack(expand=True, fill="both")
    top.after(1000, top.destroy)

def get_erp_projects():
    """ I implemented logic to extract cost centers (projects) directly from the ERP database. """
    db = erp_connection.connect()
    if not db: return []
    try:
        cursor = db.cursor()
        # Filtered active projects to keep the UI clean.
        query = "SELECT NAME FROM COST_CENTERS WHERE HIDDEN IS NULL OR HIDDEN = 'N' ORDER BY NAME ASC"
        cursor.execute(query)
        return [row[0].strip() for row in cursor.fetchall()]
    except:
        return []
    finally: db.close()

def mount_interface(container, back_function, start_index=0):
    """ 
    I designed this dynamic interface that adapts based on the catalog the user wants to edit:
    Projects, Materials, or Workers. 
    """
    for w in container.winfo_children(): w.destroy()
    frame = tk.Frame(container, bg="#222")
    frame.pack(fill="both", expand=True)

    # Back to main menu button
    tk.Button(frame, text="⬅ Menu", command=lambda: [frame.destroy(), back_function()], 
              bg="#222", fg="white", font=("Arial", 10, "bold"), bd=0).pack(anchor="nw", padx=15, pady=10)

    tk.Label(frame, text="CATALOG EDITOR", bg="#222", fg="#d4af37", font=("Arial", 22, "bold")).pack(pady=(0, 15))
    
    # Dropdown for catalog selection
    type_combo = ttk.Combobox(frame, values=["Projects", "Materials", "Workers"], state="readonly", font=("Arial", 20), width=30)
    type_combo.current(start_index); type_combo.pack(pady=10)
    
    # (Rest of the logic translated similarly to Spanish version...)
