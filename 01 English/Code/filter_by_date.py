import tkinter as tk
from tkinter import ttk, Listbox
import csv
import os
from datetime import datetime

# Local file where movement history is stored.
DB_FILE = "warehouse_history.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    I designed this custom class to recreate Google's search behavior: 
    it displays dynamic suggestions as the user types.
    """
    def __init__(self, parent, data_list, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)

        # Sorting the data. If dates are detected, they are sorted 
        # chronologically (newest first) to aid the search process.
        self.full_list = sorted(list(set(data_list)), 
                                     key=lambda x: datetime.strptime(x, "%d/%m/%Y") if self.is_date(x) else x, 
                                     reverse=True)
        self.command = command
        self.var = tk.StringVar()
        
        # Main input field
        self.entry = tk.Entry(self, textvariable=self.var, width=width, font=("Arial", 11))
        self.entry.pack(fill=tk.X)
        
        # Events to handle the search box interactivity
        self.entry.bind("<KeyRelease>", self.on_type)
        self.entry.bind("<Down>", self.move_to_list)
        self.entry.bind("<Return>", self.on_enter)

        # Floating container for search suggestions
        self.list_container = tk.Frame(self.winfo_toplevel(), bg="white", highlightbackground="gray", highlightthickness=1)
        self.lb = Listbox(self.list_container, font=("Arial", 11), height=5, bg="white", fg="black", borderwidth=0)
        self.lb.pack(fill=tk.BOTH, expand=True)
        
        self.lb.bind("<ButtonRelease-1>", self.select_item)
        self.lb.bind("<Return>", self.select_item)

        # Close the list if user clicks outside the search box
        self.winfo_toplevel().bind("<Button-1>", self.check_external_close, add="+")

    def is_date(self, text):
        """ Helper method to identify valid date formats. """
        try:
            datetime.strptime(text, "%d/%m/%Y")
            return True
        except: return False

    def on_type(self, event):
        """ Filters the suggestion list in real-time based on input. """
        if event.keysym in ('Up', 'Down', 'Return', 'Tab', 'Escape'): return
        text = self.var.get().lower()
        if not text: 
            self.close_list()
            return

        filtered = [item for item in self.full_list if text in item.lower()]
        if filtered: 
            self.show_list(filtered)
        else: 
            self.close_list()

    def select_item(self, event=None):
        """ When a suggestion is selected, update the field and execute the command. """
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

def filter_data(table, search_box):
    """ 
    Queries the CSV file and populates the table only with records 
    that exactly match the selected date. 
    """
    for item in table.get_children(): table.delete(item)
    query = search_box.get().strip()
    
    if not query or not os.path.exists(DB_FILE): return

    try:
        with open(DB_FILE, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if row and len(row) > 0:
                    if row[0].strip() == query:
                        table.insert("", 0, values=row)
    except: pass

def mount_interface(container, back_function):
    """ Sets up the search panel with a professional dark theme. """
    frame = tk.Frame(container, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menu",
                        command=lambda: [frame.destroy(), back_function()],
                        bg="#000000", fg="white", font=("Arial", 10, "bold"),
                        bd=0).pack(anchor="nw", padx=10, pady=10)
    
    tk.Label(frame, text="HISTORICAL SEARCH BY DATE", bg="black", fg="white", font=("Arial", 16, "bold")).pack(pady=10)

    search_frame = tk.Frame(frame, bg="black")
    search_frame.pack(pady=10)
    tk.Label(search_frame, text="Select a date:", bg="black", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)

    # Populating the custom search box with available dates
    date_list = get_dates()
    date_search = GoogleSearchBox(search_frame, data_list=date_list, width=20)
    date_search.pack(side=tk.LEFT, padx=10)

    # Setting up the Treeview table for results
    columns = ("Date", "Project", "Quantity", "Material", "Requested By")
    table = ttk.Treeview(frame, columns=columns, show="headings", height=15)

    for col in columns:
        table.heading(col, text=col)
        table.column(col, anchor="center")

    table.pack(pady=20, fill="x", padx=20)

    # Linking the search box with the filter function
    date_search.command = lambda: filter_data(table, date_search)
