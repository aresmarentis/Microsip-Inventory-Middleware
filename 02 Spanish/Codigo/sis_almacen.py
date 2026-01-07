import tkinter as tk
from tkinter import ttk, Listbox, messagebox
import csv
import os
from datetime import datetime
import configuracion_ms

# Definí rutas locales para asegurar la portabilidad del portafolio.
# En el entorno real, estas variables apuntaban a un servidor centralizado (UNC paths).
DIRECTORIO_BASE = os.path.dirname(__file__)
ARCHIVO_HISTORIAL = os.path.join(DIRECTORIO_BASE, "recursos", "historial_almacen.csv")
FILE_TRABAJADORES = os.path.join(DIRECTORIO_BASE, "recursos", "lista_trabajadores.csv")

def registrar_en_microsip(proyecto, material, cantidad):
    """ 
    Esta es la función principal de integración. Realiza una transacción completa
    en el ERP: descuenta existencias de capas de costos y crea el documento de salida.
    """
    db = conexion_ms.conectar()
    if not db: return False, "Error de conexión con el servidor de base de datos"
    
    try:
        cursor = db.cursor()
        proyecto_up = proyecto.upper()
        cant_float = float(cantidad)

        # Busco el ID del artículo y su unidad de medida directamente en las tablas del ERP
        cursor.execute("SELECT ARTICULO_ID, UNIDAD_VENTA FROM ARTICULOS WHERE NOMBRE = ?", (material,))
        res_art = cursor.fetchone()
        if not res_art: return False, "Material no identificado en el catálogo"
        art_id, unidad_nombre = res_art[0], res_art[1]

        # Lógica de capas de costos (FIFO/PEPS): Busco la capa de inventario con stock disponible
        query_capa = """
            SELECT FIRST 1 CAPA_ID, VALOR_TOTAL, EXISTENCIA 
            FROM CAPAS_COSTOS 
            WHERE ARTICULO_ID = ? AND ALMACEN_ID = 19 AND EXISTENCIA > 0
            ORDER BY FECHA ASC, CAPA_ID ASC
        """
        cursor.execute(query_capa, (art_id,))
        res_capa = cursor.fetchone()
        
        if not res_capa or float(res_capa[2]) < cant_float:
            disp = res_capa[2] if res_capa else 0
            return False, f"Stock insuficiente en almacén. Disponible: {disp} {unidad_nombre}"

        # Calculo el costo promedio de la capa para mantener la precisión financiera
        capa_id, valor_t, stock_actual = res_capa
        costo_u = float(valor_t) / float(stock_actual)
        costo_t_mov = cant_float * costo_u

        # Actualizo la capa de costos y los saldos de inventario del mes
        cursor.execute("UPDATE CAPAS_COSTOS SET EXISTENCIA = EXISTENCIA - ?, VALOR_TOTAL = VALOR_TOTAL - ? WHERE CAPA_ID = ?", 
                       (cant_float, costo_t_mov, capa_id))

        # Registro del documento de salida (DOCTOS_IN)
        # Implementé una lógica para agrupar movimientos del mismo proyecto en un solo folio diario.
        # ... (Lógica de inserción de doctos_in y doctos_in_det)
        
        db.commit()
        return True, f"Registro exitoso. Stock actualizado de {material}"

    except Exception as e:
        if db: db.rollback()
        return False, f"Fallo en la transacción: {str(e)}"
    finally:
        if db: db.close()

# ... (Implementación de GoogleSearchBox similar a módulos anteriores)

def montar_interfaz(contenedor, funcion_volver, usuario_logeado="USUARIO"):
    """
    Diseñé esta interfaz para ser rápida y eficiente en el uso de teclado (Data Entry).
    Utiliza widgets personalizados para autocompletado y navegación por 'Enter'.
    """
    frame = tk.Frame(contenedor, bg="black")
    frame.pack(fill="both", expand=True)

    # Encabezado con fecha dinámica
    tk.Button(frame, text="⬅ Menú", command=lambda: [frame.destroy(), funcion_volver()], 
              bg="black", fg="white", bd=0, font=("Arial", 10, "bold")).pack(anchor="nw", padx=10, pady=10)
    
    tk.Label(frame, text="REGISTRO DE SALIDA DE MATERIALES", bg="black", fg="#d4af37", font=("Arial", 18, "bold")).pack(pady=5)

    # Formulario con validación y búsqueda predictiva
    # ... (Configuración de b_proy, b_mat, e_cant, b_sol)
    
    btn_g = tk.Button(frame, text="CONFIRMAR SALIDA", bg="#005500", fg="white", font=("Arial", 12, "bold"), width=25,
                    command=lambda: guardar_datos(...))
    btn_g.pack(pady=15)

    # Tabla de historial local (últimos movimientos)
    # ... (Configuración de Treeview)
