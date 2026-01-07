import tkinter as tk
from tkinter import ttk, Listbox, messagebox
import csv
import os

# Archivo de historial donde realizo las consultas de los movimientos.
ARCHIVO_DB = "historial_almacen.csv"

class GoogleSearchBox(tk.Frame):
    """ 
    Reutilización de mi clase de búsqueda predictiva. 
    Mantiene la experiencia de usuario consistente en todos los módulos de consulta.
    """
    def __init__(self, parent, lista_datos, command=None, width=30, *args, **kwargs):
        super().__init__(parent, bg="black", *args, **kwargs)
        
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
        """ Filtro dinámico de proyectos conforme el usuario escribe. """
        if event.keysym in ('Up', 'Down', 'Return', 'Tab', 'Escape'): return
        texto = self.var.get().lower()
        if not texto: 
            self.cerrar_lista()
            return
        filtrados = [item for item in self.lista_completa if texto in item.lower()]
        if filtrados: self.mostrar_lista(filtrados)
        else: self.cerrar_lista()

    def mostrar_lista(self, items):
        """ Despliego el panel de sugerencias calculando su posición en la ventana. """
        self.lb.delete(0, tk.END)
        for item in items: self.lb.insert(tk.END, item)
        root_v = self.winfo_toplevel()
        x = self.entry.winfo_rootx() - root_v.winfo_rootx()
        y = (self.entry.winfo_rooty() - root_v.winfo_rooty()) + self.entry.winfo_height()
        w = self.entry.winfo_width()
        self.lista_container.place(x=x, y=y, width=w, height=120)
        self.lista_container.lift() 

    def seleccionar_item(self, event=None):
        """ Al seleccionar un proyecto, cierro las sugerencias y ejecuto la búsqueda. """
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

def obtener_proyectos_reales():
    """ 
    Escaneo el archivo de historial para obtener los nombres de proyectos 
    que han tenido movimientos reales, evitando duplicados.
    """
    lista = set()
    if os.path.exists(ARCHIVO_DB):
        try:
            with open(ARCHIVO_DB, mode='r', encoding='utf-8') as f:
                lector = csv.reader(f)
                for fila in lector:
                    if len(fila) > 1 and fila[1].strip():
                        # Filtro el encabezado para que no aparezca en las búsquedas
                        if fila[1].strip().lower() != "proyecto":
                            lista.add(fila[1].strip())
        except: pass
    return sorted(list(lista))

def realizar_filtrado(tabla, buscador, lbl_resultado):
    """ 
    Lógica de filtrado: recorro el historial y extraigo solo los movimientos 
    del proyecto seleccionado, mostrando un contador de resultados.
    """
    for item in tabla.get_children(): tabla.delete(item)
    buscado = buscador.get().strip().lower()
    if not buscado or not os.path.exists(ARCHIVO_DB): return

    encontrados = 0
    try:
        with open(ARCHIVO_DB, mode='r', encoding='utf-8') as archivo:
            lector = csv.reader(archivo)
            for fila in lector:
                if len(fila) > 1 and fila[1].strip().lower() == buscado:
                    # Inserto al inicio (0) para ver los registros más recientes arriba
                    tabla.insert("", 0, values=fila)
                    encontrados += 1
        lbl_resultado.config(text=f"Registros encontrados: {encontrados}")
    except Exception as e:
        messagebox.showerror("Error", f"Fallo al leer historial: {e}")

def montar_interfaz(contenedor, funcion_volver):
    """ Construcción del panel de consulta con un diseño de alto contraste. """
    frame = tk.Frame(contenedor, bg="black")
    frame.pack(fill="both", expand=True)

    tk.Button(frame, text="⬅ Menú", command=lambda: [frame.destroy(), funcion_volver()],
              bg="black", fg="white", bd=0, font=("Arial", 10, "bold")).pack(anchor="nw", padx=10, pady=10)

    tk.Label(frame, text="BÚSQUEDA POR PROYECTO", bg="black", fg="#d4af37", font=("Arial", 16, "bold")).pack(pady=20)

    frame_top = tk.Frame(frame, bg="black")
    frame_top.pack(pady=10)
    tk.Label(frame_top, text="Nombre del Proyecto:", bg="black", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)

    # Inicialización del buscador con los datos extraídos del historial
    buscador_proyecto = GoogleSearchBox(frame_top, lista_datos=obtener_proyectos_reales(), width=35)
    buscador_proyecto.pack(side=tk.LEFT, padx=10)

    # Configuración de la tabla de resultados (Treeview)
    columnas = ("Fecha", "Proyecto", "Cantidad", "Material", "Solicitante")
    tabla = ttk.Treeview(frame, columns=columnas, show="headings", height=20)

    anchos = {"Fecha": 150, "Proyecto": 300, "Cantidad": 100, "Material": 500, "Solicitante": 200}
    for c in columnas:
        tabla.heading(c, text=c)
        tabla.column(c, width=anchos.get(c, 150), anchor="center")

    tabla.pack(pady=20, anchor="center")

    lbl_resultado = tk.Label(frame, text="Esperando búsqueda...", bg="black", fg="yellow", font=("Arial", 10))
    lbl_resultado.pack(pady=10)

    # Vinculación del comando al buscador
    buscador_proyecto.command = lambda: realizar_filtrado(tabla, buscador_proyecto, lbl_resultado)
