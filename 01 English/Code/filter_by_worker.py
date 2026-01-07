import tkinter as tk
from tkinter import ttk, Listbox, messagebox
import csv
import os

# History file where I query who requested each material.
DB_FILE = "warehouse_history.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    Custom predictive search class. 
    Maintains visual and functional consistency across the entire software.
    """
    def __init__(self, parent, data_list, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)
        
        # Remove duplicates and sort the personnel list alphabetically.
        self.full_list = sorted(list(set(data_list)))
        self.command = command
        self.var = tk.StringVar()
        
        self.entry = tk.Entry(self, textvariable=self.var, width=width, font=("Arial", 11))
        self.entry.pack(fill=tk.X)
        
        # (Event bindings remain the same...)

def get_workers():
    """ 
    Extract from history the unique names of individuals who 
    have requested materials to populate search suggestions.
    """
    worker_set = set()
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    # Column 4 contains the requester's name.
                    if len(row) > 4 and row[4].strip():
                        if row[4].strip().lower() != "requested":
                            worker_set.add(row[4].strip())
        except: pass
    return sorted(list(worker_set))

def perform_filter(table, search_box):
    """ Filters and displays in the table all movements associated with a worker. """
    for item in table.get_children(): table.delete(item)
    query = search_box.get().strip().lower()
    if not query or not os.path.exists(DB_FILE): return

    try:
        with open(DB_FILE, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) > 4 and row[4].strip().lower() == query:
                    # Insert at the beginning to show recent records first.
                    table.insert("", 0, values=row)
    except: pass

def mount_interface(container, back_function):
    """ Set up the visual interface with a professional dark color scheme. """
    frame = tk.Frame(container, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menu",
                        command=lambda: [frame.destroy(), back_function()],
                        bg="#000000", fg="white", font=("Arial", 10, "bold"),
                        bd=0).pack(anchor="nw", padx=10, pady=10)

    tk.Label(frame, text="HISTORY BY WORKER", bg="black", fg="#d4af37", font=("Arial", 16, "bold")).pack(pady=20)
    # (Rest of UI logic translated accordingly...)
