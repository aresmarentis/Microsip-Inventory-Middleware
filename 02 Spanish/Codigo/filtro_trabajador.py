import tkinter as tk
from tkinter import ttk, Listbox, messagebox
import csv
import os

# Archivo de historial donde consulto quién solicitó cada material.
ARCHIVO_DB = "historial_almacen.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    Clase personalizada para la búsqueda predictiva. 
    Mantiene la coherencia visual y funcional en todo el software.
    """
    def __init__(self, parent, lista_datos, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)
        
        # Elimino duplicados y ordeno alfabéticamente la lista de personal.
        self.lista_completa = sorted(list(set(lista_datos)))
        self.command = command
        self.var = tk.StringVar()
        
        self.entry = tk.Entry(self, textvariable=self.var, width=width, font=("Arial", 11))
        self.entry.pack(fill=tk.X)
        
        self.entry.bind("<KeyRelease>", self.al_escribir)
        self.entry.bind("<Down>", self.mover_a_lista)
        self.entry.bind("<Return>", self.al_dar_enter)
        
        self.lista_container = tk.Frame(self.winfo_toplevel(), bg="white", highlightbackground="gray", highlightthickness=1)
        self.lb = Listbox(self.lista_container, font=("Arial", 11), height=5, bg="white", fg="black", borderwidth=0)
        self.lb.pack(fill=tk.BOTH, expand=True)
        
        self.lb.bind("<ButtonRelease-1>", self.seleccionar_item)
        self.lb.bind("<Return>", self.seleccionar_item)
        
        self.winfo_toplevel().bind("<Button-1>", self.verificar_cierre_externo, add="+")

    def al_escribir(self, event):
        """ Filtro el personal disponible conforme se escribe en el buscador. """
        if event.keysym in ('Up', 'Down', 'Return', 'Tab', 'Escape'): return
        texto = self.var.get().lower()
        if not texto: 
            self.cerrar_lista()
            return
        filtrados = [item for item in self.lista_completa if texto in item.lower()]
        if filtrados: self.mostrar_lista(filtrados)
        else: self.cerrar_lista()

    def mostrar_lista(self, items):
        """ Calculo la posición dinámica para que las sugerencias aparezcan bajo el buscador. """
        self.lb.delete(0, tk.END)
        for item in items: self.lb.insert(tk.END, item)
        root_v = self.winfo_toplevel()
        x = self.entry.winfo_rootx() - root_v.winfo_rootx()
        y = (self.entry.winfo_rooty() - root_v.winfo_rooty()) + self.entry.winfo_height()
        w = self.entry.winfo_width()
        self.lista_container.place(x=x, y=y, width=w, height=120)
        self.lista_container.lift() 

    def seleccionar_item(self, event=None):
        """ Actualizo el campo con el nombre seleccionado y ejecuto el filtro. """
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

def obtener_trabajadores():
    """ 
    Extraigo del historial los nombres únicos de las personas que han 
    solicitado materiales para alimentar las sugerencias.
    """
    lista = set()
    if os.path.exists(ARCHIVO_DB):
        try:
            with open(ARCHIVO_DB, mode='r', encoding='utf-8') as f:
                lector = csv.reader(f)
                for fila in lector:
                    # La columna 4 contiene el nombre de quien solicitó el material.
                    if len(fila) > 4 and fila[4].strip():
                        if fila[4].strip().lower() != "solicito":
                            lista.add(fila[4].strip())
        except: pass
    return sorted(list(lista))

def filtrar(tabla, buscador):
    """ Filtro y muestro en la tabla todos los movimientos asociados a un trabajador. """
    for item in tabla.get_children(): tabla.delete(item)
    buscado = buscador.get().strip().lower()
    if not buscado or not os.path.exists(ARCHIVO_DB): return

    try:
        with open(ARCHIVO_DB, mode='r', encoding='utf-8') as f:
            lector = csv.reader(f)
            for fila in lector:
                if len(fila) > 4 and fila[4].strip().lower() == buscado:
                    # Inserto al principio para mostrar registros recientes primero.
                    tabla.insert("", 0, values=fila)
    except: pass

def montar_interfaz(contenedor, funcion_volver):
    """ Configuro la interfaz visual con un esquema de colores profesional y oscuro. """
    frame = tk.Frame(contenedor, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menú",
                        command=lambda: [frame.destroy(), funcion_volver()],
                        bg="#000000", fg="white", font=("Arial", 10, "bold"),
                        bd=0).pack(anchor="nw", padx=10, pady=10)

    tk.Label(frame, text="HISTORIAL POR TRABAJADOR", bg="black", fg="#d4af37", font=("Arial", 16, "bold")).pack(pady=20)

    frame_busq = tk.Frame(frame, bg="black")
    frame_busq.pack(pady=10)
    tk.Label(frame_busq, text="Nombre del Solicitante:", bg="black", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)

    # Inicializo el buscador predictivo con la lista de trabajadores.
    buscador_trabajador = GoogleSearchBox(frame_busq, lista_datos=obtener_trabajadores(), width=30)
    buscador_trabajador.pack(side=tk.LEFT, padx=10)

    # Estructura y diseño de la tabla de resultados.
    columnas = ("Fecha", "Proyecto", "Cantidad", "Material", "Solicitante")
    tabla = ttk.Treeview(frame, columns=columnas, show="headings", height=15)

    anchos = {"Fecha": 150, "Proyecto": 300, "Cantidad": 100, "Material": 500, "Solicitante": 200}
    for col in columnas:
        tabla.heading(col, text=col)
        tabla.column(col, width=anchos.get(col, 150), anchor="center")

    tabla.pack(pady=20, anchor="center")

    # Conecto el componente de búsqueda con la función de filtrado.
    buscador_trabajador.command = lambda: filtrar(tabla, buscador_trabajador)
