import tkinter as tk
from tkinter import ttk, Listbox
import csv
import os
from datetime import datetime

# Archivo donde se almacena el historial de movimientos localmente.
ARCHIVO_DB = "historial_almacen.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    Diseñé esta clase personalizada para recrear el comportamiento de búsqueda 
    de Google: muestra sugerencias dinámicas mientras el usuario escribe.
    """
    def __init__(self, parent, lista_datos, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)

        # Ordeno la lista completa. Si detecto que son fechas, las ordeno 
        # cronológicamente (más recientes primero) para facilitar la búsqueda.
        self.lista_completa = sorted(list(set(lista_datos)), 
                                     key=lambda x: datetime.strptime(x, "%d/%m/%Y") if self.es_fecha(x) else x, 
                                     reverse=True)
        self.command = command
        self.var = tk.StringVar()
        
        # Campo de entrada principal
        self.entry = tk.Entry(self, textvariable=self.var, width=width, font=("Arial", 11))
        self.entry.pack(fill=tk.X)
        
        # Eventos para controlar la interactividad del buscador
        self.entry.bind("<KeyRelease>", self.al_escribir)
        self.entry.bind("<Down>", self.mover_a_lista)
        self.entry.bind("<Return>", self.al_dar_enter)

        # Contenedor flotante para las sugerencias de búsqueda
        self.lista_container = tk.Frame(self.winfo_toplevel(), bg="white", highlightbackground="gray", highlightthickness=1)
        self.lb = Listbox(self.lista_container, font=("Arial", 11), height=5, bg="white", fg="black", borderwidth=0)
        self.lb.pack(fill=tk.BOTH, expand=True)
        
        self.lb.bind("<ButtonRelease-1>", self.seleccionar_item)
        self.lb.bind("<Return>", self.seleccionar_item)

        # Cierro la lista si el usuario hace clic fuera del buscador
        self.winfo_toplevel().bind("<Button-1>", self.verificar_cierre_externo, add="+")

    def es_fecha(self, texto):
        """ Método de ayuda para identificar formatos de fecha válidos. """
        try:
            datetime.strptime(texto, "%d/%m/%Y")
            return True
        except: return False

    def al_escribir(self, event):
        """ Filtro la lista de sugerencias en tiempo real basado en lo que se escribe. """
        if event.keysym in ('Up', 'Down', 'Return', 'Tab', 'Escape'): return
        texto = self.var.get().lower()
        if not texto: 
            self.cerrar_lista()
            return

        filtrados = [item for item in self.lista_completa if texto in item.lower()]
        if filtrados: 
            self.mostrar_lista(filtrados)
        else: 
            self.cerrar_lista()

    def mostrar_lista(self, items):
        """ Calculo la posición de la ventana flotante de sugerencias dinámicamente. """
        self.lb.delete(0, tk.END)
        for item in items: self.lb.insert(tk.END, item)

        root_v = self.winfo_toplevel()
        x = self.entry.winfo_rootx() - root_v.winfo_rootx()
        y = (self.entry.winfo_rooty() - root_v.winfo_rooty()) + self.entry.winfo_height()
        w = self.entry.winfo_width()
        
        self.lista_container.place(x=x, y=y, width=w, height=120)
        self.lista_container.lift() 

    def seleccionar_item(self, event=None):
        """ Al seleccionar una sugerencia, actualizo el campo de texto y ejecuto la acción. """
        try:
            index = self.lb.curselection()
            if not index: return
            seleccion = self.lb.get(index)
            self.var.set(seleccion)
            self.cerrar_lista()
            if self.command: self.command()
        except: pass

    def cerrar_lista(self):
        self.lista_container.place_forget()

    def get(self): return self.var.get()

def filtrar(tabla, buscador):
    """ 
    Consulto el archivo CSV y lleno la tabla visual solo con los registros 
    que coinciden exactamente con la fecha seleccionada. 
    """
    for item in tabla.get_children(): tabla.delete(item)
    buscado = buscador.get().strip()
    
    if not buscado or not os.path.exists(ARCHIVO_DB): return

    try:
        with open(ARCHIVO_DB, mode='r', encoding='utf-8') as f:
            lector = csv.reader(f)
            for fila in lector:
                if fila and len(fila) > 0:
                    if fila[0].strip() == buscado:
                        tabla.insert("", 0, values=fila)
    except: pass

def montar_interfaz(contenedor, funcion_volver):
    """ Monto el panel de búsqueda con un diseño oscuro y profesional. """
    frame = tk.Frame(contenedor, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menú",
                        command=lambda: [frame.destroy(), funcion_volver()],
                        bg="#000000", fg="white", font=("Arial", 10, "bold"),
                        bd=0).pack(anchor="nw", padx=10, pady=10)
    
    tk.Label(frame, text="BÚSQUEDA HISTÓRICA POR FECHA", bg="black", fg="white", font=("Arial", 16, "bold")).pack(pady=10)

    frame_busq = tk.Frame(frame, bg="black")
    frame_busq.pack(pady=10)
    tk.Label(frame_busq, text="Seleccione una fecha:", bg="black", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)

    # Cargo las fechas disponibles en el buscador personalizado
    lista_fechas = obtener_fechas()
    buscador_fecha = GoogleSearchBox(frame_busq, lista_datos=lista_fechas, width=20)
    buscador_fecha.pack(side=tk.LEFT, padx=10)

    # Configuro la tabla (Treeview) para mostrar los resultados
    columnas = ("Fecha", "Proyecto", "Cantidad", "Material", "Solicitante")
    tabla = ttk.Treeview(frame, columns=columnas, show="headings", height=15)

    for col in columnas:
        tabla.heading(col, text=col)
        tabla.column(col, anchor="center")

    tabla.pack(pady=20, fill="x", padx=20)

    # Conecto el buscador con la función de filtrado
    buscador_fecha.command = lambda: filtrar(tabla, buscador_fecha)
