import tkinter as tk
from tkinter import messagebox, ttk
import os
import sqlite3 
from datetime import datetime

# Import custom modules.
# This structure demonstrates a modular and scalable architecture.
import warehouse_logic      
import catalog_editor      
import filter_by_project  
import filter_by_worker     
import filter_by_material   
import filter_by_date      
import pdf_reports          
import user_management     

# Path configuration. In production, the system points to a central server.
# For portfolio purposes, a relative path to the script directory is used.
BASE_DIR = os.path.dirname(__file__)
RESOURCES = os.path.join(BASE_DIR, "resources")

def get_path(filename):
    """ Centralized path management for easy network deployment. """
    return os.path.join(RESOURCES, filename)

# Global session variables
IS_ADMIN = False
CURRENT_USER = ""

def apply_hover(button, hover_color, original_color):
    """ Enhanced User Experience (UX) through visual feedback. """
    button.bind("<Enter>", lambda e: button.config(bg=hover_color))
    button.bind("<Leave>", lambda e: button.config(bg=original_color))

def verify_credentials(user, password):
    """ Validates access by querying the SQLite security database. """
    try:
        db_path = get_path('users.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT role, username FROM users WHERE username = ? AND password = ?", (user, password))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return True, (result[0].upper() in ["ADMINISTRATOR", "ADMIN"]), result[1]
    except Exception as e:
        messagebox.showerror("Connection Error", f"Could not access security server: {e}")
    return False, False, ""

# (The rest of the logic translated as in the Spanish version)
