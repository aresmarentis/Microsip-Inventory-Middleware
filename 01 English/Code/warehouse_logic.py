import tkinter as tk
from tkinter import ttk, Listbox, messagebox
import csv
import os
from datetime import datetime
import config_ms

# Local paths for portfolio portability.
BASE_DIR = os.path.dirname(__file__)
HISTORY_FILE = os.path.join(BASE_DIR, "..", "resources", "warehouse_history.csv")
WORKERS_FILE = os.path.join(BASE_DIR, "..", "resources", "workers_list.csv")

def register_in_erp(project, material, quantity):
    """ 
    Main integration function. It performs a database transaction:
    updates stock layers and generates the warehouse exit document.
    """
    db = erp_connection.connect()
    if not db: return False, "ERP Server connection error"
    
    try:
        cursor = db.cursor()
        project_up = project.upper()
        qty_float = float(quantity)

        # Query item ID and unit of measure
        cursor.execute("SELECT ARTICULO_ID, UNIDAD_VENTA FROM ARTICULOS WHERE NOMBRE = ?", (material,))
        art_res = cursor.fetchone()
        if not art_res: return False, "Item not found in catalog"
        art_id, unit_name = art_res[0], art_res[1]

        # Cost Layer Logic (FIFO)
        query_layer = """
            SELECT FIRST 1 CAPA_ID, VALOR_TOTAL, EXISTENCIA 
            FROM CAPAS_COSTOS 
            WHERE ARTICULO_ID = ? AND ALMACEN_ID = 19 AND EXISTENCIA > 0
            ORDER BY FECHA ASC, CAPA_ID ASC
        """
        cursor.execute(query_layer, (art_id,))
        layer_res = cursor.fetchone()
        
        if not layer_res or float(layer_res[2]) < qty_float:
            available = layer_res[2] if layer_res else 0
            return False, f"Insufficient stock. Available: {available} {unit_name}"

        # Calculate costs and update
        layer_id, total_val, current_stock = layer_res
        unit_cost = float(total_val) / float(current_stock)
        total_mov_cost = qty_float * unit_cost

        cursor.execute("UPDATE CAPAS_COSTOS SET EXISTENCIA = EXISTENCIA - ?, VALOR_TOTAL = VALOR_TOTAL - ? WHERE CAPA_ID = ?", 
                       (qty_float, total_mov_cost, layer_id))
        
        db.commit()
        return True, f"Success. {material} stock updated."

    except Exception as e:
        if db: db.rollback()
        return False, f"Transaction failed: {str(e)}"
    finally:
        if db: db.close()

def mount_interface(container, back_function, user_role="USER"):
    """
    Builds the main warehouse registration interface.
    """
    for widget in container.winfo_children():
        widget.destroy()

    frame = tk.Frame(container, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menu", command=lambda: [frame.destroy(), back_function()], 
              bg="black", fg="white", bd=0, font=("Arial", 10, "bold")).pack(anchor="nw", padx=10, pady=10)
    
    tk.Label(frame, text="WAREHOUSE EXIT REGISTRATION", bg="black", fg="#d4af37", font=("Arial", 18, "bold")).pack(pady=20)

    # Simplified form for demonstration
    tk.Label(frame, text="Project / material entry fields would be placed here.", fg="white", bg="black").pack(pady=10)
    
    tk.Button(frame, text="SAVE REGISTRATION", bg="#005500", fg="white", font=("Arial", 12, "bold"), width=25).pack(pady=20)
