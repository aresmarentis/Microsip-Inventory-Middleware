import ctypes
import sys
import traceback
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import os

# Definí un AppUserModelID único para que Windows reconozca mi sistema como 
# una aplicación independiente y no solo como un script de Python.
myappid = 'mi.portafolio.sistema_almacen.v1'
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

def lanzar():
    """ 
    Diseñé este lanzador para separar el ejecutable de la lógica del negocio.
    Esto me permite actualizar el sistema en el servidor sin tener que 
    reinstalar el programa en cada computadora de los trabajadores.
    """
    # En producción, esta ruta apunta a la carpeta compartida en el servidor.
    # Para el portafolio, uso una ruta local relativa.
    ruta_sistema = os.path.dirname(__file__)

    try:
        # Inserto la ruta en el sys.path para que Python pueda importar 
        # los módulos desde la carpeta centralizada.
        if ruta_sistema not in sys.path:
            sys.path.insert(0, ruta_sistema)

        import menu_principal
        menu_principal.main()

    except Exception:
        # Implementé un sistema de logs automático. Si el programa falla,
        # el error se guarda en un archivo para poder analizarlo después.
        error_detalle = traceback.format_exc()
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            ruta_logs = os.path.join(ruta_sistema, "logs")
            os.makedirs(ruta_logs, exist_ok=True)

            with open(
                os.path.join(ruta_logs, "errores.log"),
                "a",
                encoding="utf-8"
            ) as f:
                f.write(f"\n[{fecha}]\n{error_detalle}\n")
        except:
            pass  

        # Feedback amigable para el usuario final en caso de error crítico.
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Error de Inicio",
            "No se pudo conectar con el servidor de aplicaciones.\n\n"
            "El incidente ha sido registrado para revisión técnica."
        )

if __name__ == "__main__":
    lanzar()
