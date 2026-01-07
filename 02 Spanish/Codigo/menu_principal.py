import tkinter as tk
from tkinter import messagebox, ttk
import os
import sys  
import sqlite3 
from datetime import datetime

# Importación de módulos personalizados. 
# Esta estructura demuestra una arquitectura modular y escalable.
import sis_almacen        
import editar_lis        
import filtro_proy         
import filtro_trabajador   
import filtro_material    
import filtro_fecha         
import repo_pdf             
import gestion_usua

# Configuración de rutas. En producción, el sistema apunta a un servidor central.
# Para el portafolio, se utiliza una ruta relativa al directorio del script.
DIRECTORIO_BASE = os.path.dirname(__file__)
RECURSOS = os.path.join(DIRECTORIO_BASE, "recursos")

def obtener_ruta(archivo):
    """ Centralicé la gestión de rutas para facilitar el despliegue en red. """
    return os.path.join(RECURSOS, archivo)

# Variables globales de sesión
ES_ADMIN = False
USUARIO_ACTUAL = ""

def aplicar_hover(boton, color_encima, color_original):
    """ Mejora de la Experiencia de Usuario (UX) mediante feedback visual. """
    boton.bind("<Enter>", lambda e: boton.config(bg=color_encima))
    boton.bind("<Leave>", lambda e: boton.config(bg=color_original))

def verificar_credenciales(usuario, password):
    """ Valida el acceso consultando la base de datos de seguridad SQLite. """
    try:
        ruta_db = obtener_ruta('usuarios.db')
        conn = sqlite3.connect(ruta_db)
        cursor = conn.cursor()
        cursor.execute("SELECT rol, usuario FROM usuarios WHERE usuario = ? AND contrasena = ?", (usuario, password))
        resultado = cursor.fetchone()
        conn.close()
        
        if resultado:
            return True, (resultado[0].upper() in ["ADMINISTRADOR", "ADMIN"]), resultado[1]
    except Exception as e:
        messagebox.showerror("Error de Conexión", f"No se pudo acceder al servidor de seguridad: {e}")
    return False, False, ""

# --- CONFIGURACIÓN DE LA VENTANA PRINCIPAL ---
ventana = tk.Tk()
ventana.title("SISTEMA DE GESTIÓN EMPRESARIAL - ALMACÉN")
ventana.configure(bg="#1a1a1a")

# Manejo del icono del sistema
try:
    ruta_ico = obtener_ruta("icon.ico")
    if os.path.exists(ruta_ico): ventana.iconbitmap(ruta_ico)
except: pass

# Maximización automática para aprovechar el espacio de pantalla
try: ventana.state('zoomed') 
except: ventana.attributes('-zoomed', True)

contenedor_principal = tk.Frame(ventana, bg="#1a1a1a")
contenedor_principal.pack(fill="both", expand=True)

def limpiar_interfaz():
    """ Elimina los widgets actuales para permitir la navegación entre módulos. """
    for widget in contenedor_principal.winfo_children(): widget.destroy()

# --- FUNCIONES DE NAVEGACIÓN (INYECCIÓN DE DEPENDENCIAS) ---
# Diseñé estas funciones para montar los diferentes módulos dentro del contenedor principal,
# pasando una función callback para permitir el retorno al menú.

def ir_a_menu():
    limpiar_interfaz()
    dibujar_menu()

def ir_a_almacen():
    limpiar_interfaz()
    sistema_almacen.montar_interfaz(contenedor_principal, ir_a_menu, "ADMIN" if ES_ADMIN else "OPERADOR")

def ir_a_editor():
    if not ES_ADMIN: return
    limpiar_interfaz()
    editor_listas.montar_interfaz(contenedor_principal, ir_a_menu)

def ir_a_gestion_usuarios():
    limpiar_interfaz()
    gestion_usuarios.montar_interfaz(contenedor_principal, ir_a_menu, USUARIO_ACTUAL)

# (Aquí se incluyen las funciones para ir_a_filtro_proy, trab, mat, etc.)

def dibujar_login():
    """ Construye la pantalla de acceso inicial con diseño Dark Mode. """
    limpiar_interfaz()
    frame_login = tk.Frame(contenedor_principal, bg="#1a1a1a")
    frame_login.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(frame_login, text="CONTROL DE ACCESO", font=("Arial", 16, "bold"), fg="#d4af37", bg="#1a1a1a").pack(pady=10)
    
    # Entradas de texto
    tk.Label(frame_login, text="Usuario:", font=("Arial", 12), fg="white", bg="#1a1a1a").pack(anchor="w")
    entry_user = tk.Entry(frame_login, font=("Arial", 12), width=25)
    entry_user.pack(pady=5)
    
    tk.Label(frame_login, text="Contraseña:", font=("Arial", 12), fg="white", bg="#1a1a1a").pack(anchor="w")
    entry_pass = tk.Entry(frame_login, font=("Arial", 12), width=25, show="*")
    entry_pass.pack(pady=5)

    def intentar_entrar(event=None):
        global ES_ADMIN, USUARIO_ACTUAL
        exito, es_admin_real, nombre = verificar_credenciales(entry_user.get(), entry_pass.get())
        if exito:
            ES_ADMIN = es_admin_real
            USUARIO_ACTUAL = nombre
            ir_a_menu()
        else:
            messagebox.showerror("Error", "Las credenciales ingresadas son incorrectas.")

    btn = tk.Button(frame_login, text="INGRESAR", command=intentar_entrar, bg="#d4af37", font=("Arial", 12, "bold"), width=20, bd=0)
    btn.pack(pady=20)
    aplicar_hover(btn, "#f1c40f", "#d4af37")

def dibujar_menu():
    """ Construye el panel central con las herramientas disponibles según el rol. """
    tk.Label(contenedor_principal, text=f"Sesión activa: {USUARIO_ACTUAL} | {datetime.now().strftime('%d/%m/%Y')}", 
             fg="#666666", bg="#1a1a1a", font=("Arial", 9)).pack(anchor="ne", padx=20, pady=10)

    # Botones principales de operación
    btn_salida = tk.Button(contenedor_principal, text="REGISTRAR SALIDA DE ALMACÉN", command=ir_a_almacen, bg="#0055a5", fg="white", font=("Arial", 14, "bold"), width=35, bd=0)
    btn_salida.pack(pady=5)
    aplicar_hover(btn_salida, "#0078d7", "#0055a5")

    if ES_ADMIN:
        # Opciones exclusivas para perfiles de administración
        btn_repo = tk.Button(contenedor_principal, text="DESCARGAR REPORTE DE INVENTARIO (PDF)", command=reportes_pdf.generar_reporte_existencias, bg="#004400", fg="white", font=("Arial", 11, "bold"), width=40, bd=0)
        btn_repo.pack(pady=15)
        aplicar_hover(btn_repo, "#006600", "#004400")
        
        btn_gest = tk.Button(contenedor_principal, text="GESTIÓN DE USUARIOS", command=ir_a_gestion_usuarios, bg="#d4af37", fg="black", font=("Arial", 10, "bold"), width=40, bd=0)
        btn_gest.pack(pady=5)
        aplicar_hover(btn_gest, "#f1c40f", "#d4af37")

    # Botones de cierre y salida
    btn_salir = tk.Button(contenedor_principal, text="SALIR DEL SISTEMA", command=ventana.destroy, bg="#770000", fg="white", font=("Arial", 10, "bold"), width=20, bd=0)
    btn_salir.pack(pady=20)
    aplicar_hover(btn_salir, "#aa0000", "#770000")

def main():
    dibujar_login()
    ventana.mainloop()

if __name__ == "__main__":
    main()
