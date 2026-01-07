import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
import configuracion_ms

# Definí los archivos locales para manejar el catálogo de personal de forma independiente al ERP.
FILE_TRABAJADORES = "lista_trabajadores.csv"

def mostrar_mensaje_temporal(root, mensaje):
    """ Creé esta función para dar feedback visual rápido al usuario sin interrumpir su flujo con pop-ups. """
    top = tk.Toplevel(root)
    top.overrideredirect(True)
    x = root.winfo_x() + (root.winfo_width() // 2) - 100
    y = root.winfo_y() + (root.winfo_height() // 2) - 30
    top.geometry(f"250x60+{x}+{y}")
    top.configure(bg="#005500") 
    label = tk.Label(top, text=mensaje, fg="white", bg="#005500", font=("Arial", 12, "bold"))
    label.pack(expand=True, fill="both")
    top.after(1000, top.destroy)

def obtener_proyectos_microsip():
    """ Aquí implementé la lógica para extraer centros de costo (proyectos) desde el ERP Microsip. """
    db = conexion_ms.conectar()
    if not db: return []
    try:
        cursor = db.cursor()
        # Intenté filtrar solo los proyectos activos para mantener la interfaz limpia.
        query = "SELECT NOMBRE FROM CENTROS_COSTO WHERE OCULTO IS NULL OR OCULTO = 'N' ORDER BY NOMBRE ASC"
        cursor.execute(query)
        return [row[0].strip() for row in cursor.fetchall()]
    except:
        return []
    finally: db.close()

def agregar_item_microsip(nombre, linea_nom, unidad_nom, clave, listbox, en, cl, cu, ec):
    """ 
    Esta es una de las funciones más complejas del sistema. 
    Permite registrar nuevos materiales directamente en el ERP Microsip 
    manejando llaves primarias automáticas y relaciones entre tablas.
    """
    if not (nombre and linea_nom and unidad_nom):
        messagebox.showwarning("Faltan datos", "Campos obligatorios.")
        return
    db = conexion_ms.conectar()
    if not db: return
    try:
        cursor = db.cursor()
        # Obtengo el último ID para simular un autoincremento seguro en Firebird.
        cursor.execute("SELECT MAX(ARTICULO_ID) FROM ARTICULOS")
        max_art = cursor.fetchone()[0]
        art_id = (max_art + 1) if max_art else 1
        
        cursor.execute("SELECT LINEA_ARTICULO_ID FROM LINEAS_ARTICULOS WHERE NOMBRE = ?", (linea_nom,))
        lin_id = cursor.fetchone()[0]

        # Registro el artículo principal
        cursor.execute("INSERT INTO ARTICULOS (ARTICULO_ID, NOMBRE, LINEA_ARTICULO_ID, UNIDAD_VENTA, UNIDAD_COMPRA, ESTATUS, ES_ALMACENABLE) VALUES (?, ?, ?, ?, ?, 'A', 'S')", 
                       (art_id, nombre.upper(), lin_id, unidad_nom, unidad_nom))

        # Si el usuario ingresó una clave, la asocio en la tabla de claves de artículos.
        if clave.strip():
            cursor.execute("SELECT MAX(CLAVE_ARTICULO_ID) FROM CLAVES_ARTICULOS")
            max_cla = cursor.fetchone()[0]
            cla_id = (max_cla + 1) if max_cla else 1
            cursor.execute("INSERT INTO CLAVES_ARTICULOS (CLAVE_ARTICULO_ID, ARTICULO_ID, CLAVE_ARTICULO, ROL_CLAVE_ART_ID) VALUES (?, ?, ?, 17)", 
                            (cla_id, art_id, clave.upper()))
        
        db.commit()
        mostrar_mensaje_temporal(listbox.master, "¡Material Guardado!")
        cargar_materiales_microsip(listbox)
    except Exception as e:
        db.rollback()
        messagebox.showerror("Error", str(e))
    finally: db.close()

def montar_interfaz(contenedor, funcion_volver, indice_inicio=0):
    """ 
    Diseñé esta interfaz dinámica que cambia según el catálogo que el usuario desea editar:
    Proyectos, Materiales o Trabajadores. 
    """
    for w in contenedor.winfo_children(): w.destroy()
    frame = tk.Frame(contenedor, bg="#222")
    frame.pack(fill="both", expand=True)

    # Botón de retorno al menú principal
    tk.Button(frame, text="⬅ Menú", command=lambda: [frame.destroy(), funcion_volver()], 
              bg="#222", fg="white", font=("Arial", 10, "bold"), bd=0).pack(anchor="nw", padx=15, pady=10)

    tk.Label(frame, text="EDITOR DE CATÁLOGOS", bg="#222", fg="#d4af37", font=("Arial", 22, "bold")).pack(pady=(0, 15))
    
    # Menú desplegable para seleccionar qué catálogo editar
    combo_tipo = ttk.Combobox(frame, values=["Proyectos", "Materiales", "Trabajadores"], state="readonly", font=("Arial", 20), width=30)
    combo_tipo.current(indice_inicio); combo_tipo.pack(pady=10)
    
    # Contenedores dinámicos para los controles
    frame_dinamico = tk.Frame(frame, bg="#222"); frame_dinamico.pack(pady=15)
    lb_frame = tk.Frame(frame, bg="#222"); lb_frame.pack(pady=10)
    lb = tk.Listbox(lb_frame, width=65, height=10, font=("Arial", 14))
    lb.pack(side=tk.LEFT)
    sc = tk.Scrollbar(lb_frame, command=lb.yview); sc.pack(side=tk.RIGHT, fill=tk.Y); lb.config(yscrollcommand=sc.set)

    btn_accion = tk.Button(frame, text="ACCION", bg="#880000", fg="white", font=("Arial", 11, "bold"), width=25)
    btn_accion.pack(pady=15)

    def switch_vista(event=None):
        """ Esta función recrea los campos de entrada dependiendo de lo seleccionado. """
        for w in frame_dinamico.winfo_children(): w.destroy()
        tipo = combo_tipo.get()
        
        if tipo == "Proyectos":
            btn_accion.config(text="OCULTAR PROYECTO", bg="#550000", command=lambda: ocultar_proyecto_microsip(lb, combo_tipo))
            # ... (Lógica de formulario de proyectos)
        elif tipo == "Materiales":
            btn_accion.config(text="ELIMINAR ARTÍCULO", bg="#880000", command=lambda: borrar_item_microsip(lb))
            # ... (Lógica de formulario de materiales con Líneas y Unidades)
        else:
            btn_accion.config(text="BORRAR TRABAJADOR", bg="#880000", command=lambda: borrar_item_csv(lb, combo_tipo))
        
        cargar_lista_visual(lb, combo_tipo)

    combo_tipo.bind("<<ComboboxSelected>>", switch_vista)
    switch_vista()
