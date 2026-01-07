import tkinter as tk
from tkinter import ttk, Listbox
import csv
import os

# History file for local database queries.
DB_FILE = "warehouse_history.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    I reused my custom search component to maintain visual consistency 
    throughout the system and enhance User Experience (UX).
    """
    def __init__(self, parent, data_list, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)
        
        self.full_list = sorted(list(set(data_list)))
        self.command = command
        self.var = tk.StringVar()
        
        self.entry = tk.Entry(self, textvariable=self.var, width=width, font=("Arial", 11))
        self.entry.pack(fill=tk.X)
        
        self.entry.bind("<KeyRelease>", self.on_type)
        self.entry.bind("<Down>", self.move_to_list)
        self.entry.bind("<Return>", self.on_enter)
        
        self.list_container = tk.Frame(self.winfo_toplevel(), bg="white", highlightbackground="gray", highlightthickness=1)
        self.lb = Listbox(self.list_container, font=("Arial", 11), height=5, bg="white", fg="black", borderwidth=0)
        self.lb.pack(fill=tk.BOTH, expand=True)
        
        self.lb.bind("<ButtonRelease-1>", self.select_item)
        self.lb.bind("<Return>", self.select_item)
        
        self.winfo_toplevel().bind("<Button-1>", self.check_external_close, add="+")

    def on_type(self, event):
        """ Real-time filtering of material suggestions. """
        if event.keysym in ('Up', 'Down', 'Return', 'Tab', 'Escape'): return
        text = self.var.get().lower()
        if not text: 
            self.close_list()
            return

        filtered = [item for item in self.full_list if text in item.lower()]
        if filtered: self.show_list(filtered)
        else: self.close_list()

    def select_item(self, event=None):
        """ Capture the selected material and trigger the search automatically. """
        try:
            index = self.lb.curselection()
            if not index: return
            selection = self.lb.get(index)
            self.var.set(selection)
            self.close_list()
            if self.command: self.command()
        except: pass

    def close_list(self):
        self.list_container.place_forget()

    def get(self): return self.var.get()

def get_materials():
    """ 
    Extract the unique materials list from the history 
    to populate the search engine suggestions.
    """
    data = set()
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) > 3 and row[3].strip():
                        if row[3].strip().lower() != "material":
                            data.add(row[3].strip())
        except: pass
    return sorted(list(data))

def filter_results(table, search_box):
    """ Filters the history records by material name. """
    for item in table.get_children(): table.delete(item)
    query = search_box.get().strip().lower()
    
    if not query or not os.path.exists(DB_FILE): return

    try:
        with open(DB_FILE, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) > 3 and row[3].strip().lower() == query:
                    table.insert("", 0, values=row)
    except: pass

def mount_interface(container, back_function):
    """ Build the search interface with a modern dark theme. """
    frame = tk.Frame(container, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menu",
                        command=lambda: [frame.destroy(), back_function()],
                        bg="#000000", fg="white", font=("Arial", 10, "bold"),
                        bd=0).pack(anchor="nw", padx=10, pady=10)
    
    tk.Label(frame, text="SEARCH BY MATERIAL", bg="black", fg="white", font=("Arial", 16, "bold")).pack(pady=10)

    search_frame = tk.Frame(frame, bg="black")
    search_frame.pack(pady=10)
    tk.Label(search_frame, text="Material Name:", bg="black", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)

    materials_list = get_materials()
    material_search = GoogleSearchBox(search_frame, data_list=materials_list, width=35)
    material_search.pack(side=tk.LEFT, padx=10)

    columns = ("Date", "Project", "Quantity", "Material", "Requested By")
    table = ttk.Treeview(container, columns=columns, show="headings", height=15)
    # (Column configuration remains similar...)
