import tkinter as tk
from tkinter import ttk, Listbox, messagebox
import csv
import os

# History file for querying movement records.
DB_FILE = "warehouse_history.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    Reusing my predictive search class. 
    Maintains a consistent user experience across all query modules.
    """
    def __init__(self, parent, data_list, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)
        
        self.full_list = sorted(list(set(data_list)))
        self.command = command
        self.var = tk.StringVar()
        
        self.entry = tk.Entry(self, textvariable=self.var, width=width, font=("Arial", 11))
        self.entry.pack(fill=tk.X)
        
        # (Event bindings remain the same...)

    def on_type(self, event):
        """ Dynamic project filtering as the user types. """
        if event.keysym in ('Up', 'Down', 'Return', 'Tab', 'Escape'): return
        text = self.var.get().lower()
        if not text: 
            self.close_list()
            return
        filtered = [item for item in self.full_list if text in item.lower()]
        if filtered: self.show_list(filtered)
        else: self.close_list()

def get_real_projects():
    """ 
    I scan the history file to retrieve project names that have 
    actual movement records, avoiding duplicates.
    """
    project_set = set()
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) > 1 and row[1].strip():
                        # Filter header so it doesn't show in searches
                        if row[1].strip().lower() != "project":
                            project_set.add(row[1].strip())
        except: pass
    return sorted(list(project_set))

def perform_filtering(table, search_box, result_label):
    """ 
    Filtering logic: I go through the history and extract only 
    movements for the selected project, showing a result counter.
    """
    for item in table.get_children(): table.delete(item)
    query = search_box.get().strip().lower()
    if not query or not os.path.exists(DB_FILE): return

    count = 0
    try:
        with open(DB_FILE, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) > 1 and row[1].strip().lower() == query:
                    # Insert at index 0 to see newest records first
                    table.insert("", 0, values=row)
                    count += 1
        result_label.config(text=f"Records found: {count}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read history: {e}")

def mount_interface(container, back_function):
    """ Building the query panel with a high-contrast design. """
    frame = tk.Frame(container, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menu", command=lambda: [frame.destroy(), back_function()],
              bg="black", fg="white", bd=0, font=("Arial", 10, "bold")).pack(anchor="nw", padx=10, pady=10)

    tk.Label(frame, text="SEARCH BY PROJECT", bg="black", fg="#d4af37", font=("Arial", 16, "bold")).pack(pady=20)
    # (Rest of UI logic translated accordingly...)
