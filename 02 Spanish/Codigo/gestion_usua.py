import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import os

# Definí la ruta de la base de datos de forma local para el portafolio.
# En la vida real, esto apuntaba a una ruta de red compartida para centralizar los accesos.
DIRECTORIO_ACTUAL = os.path.dirname(__file__)
RUTA_DB = os.path.join(DIRECTORIO_ACTUAL, "recursos", "usuarios.db")

def montar_interfaz(contenedor, volver_callback, usuario_logueado):
    """
    Diseñé esta interfaz para que el administrador pueda dar de alta o baja al personal.
    Implementé una lógica de "Super Usuario" para restringir acciones críticas.
    """
    for widget in contenedor.winfo_children():
        widget.destroy()

    # Aquí controlo los privilegios. Si el usuario es 'ares' (mi login de desarrollador),
    # activo funciones especiales como ver contraseñas o eliminar registros.
    usuario_logueado = usuario_logueado.lower()
    es_super_admin = (usuario_logueado == "admin" or usuario_logueado == "ares")

    frame_main = tk.Frame(contenedor, bg="#1a1a1a")
    frame_main.pack(fill="both", expand=True)

    tk.Label(frame_main, text="PANEL DE SEGURIDAD Y USUARIOS", font=("Arial", 18, "bold"), fg="#d4af37", bg="#1a1a1a").pack(pady=20)

    # Formulario de entrada de datos
    frame_form = tk.LabelFrame(frame_main, text=" Registro de Nuevo Usuario ", bg="#1a1a1a", fg="white", padx=20, pady=20)
    frame_form.pack(pady=10)

    tk.Label(frame_form, text="Nombre de Usuario:", bg="#1a1a1a", fg="white").grid(row=0, column=0, sticky="e", pady=5)
    ent_user = tk.Entry(frame_form, font=("Arial", 12))
    ent_user.grid(row=0, column=1, padx=10, pady=5)

    tk.Label(frame_form, text="Contraseña:", bg="#1a1a1a", fg="white").grid(row=1, column=0, sticky="e", pady=5)
    ent_pass = tk.Entry(frame_form, font=("Arial", 12))
    ent_pass.grid(row=1, column=1, padx=10, pady=5)

    cmb_rol = ttk.Combobox(frame_form, values=["ADMINISTRADOR", "OPERADOR"], state="readonly", font=("Arial", 11))
    cmb_rol.set("OPERADOR")
    cmb_rol.grid(row=2, column=1, pady=10)

    # Tabla visual para mostrar los usuarios registrados
    tree_frame = tk.Frame(frame_main, bg="#1a1a1a")
    tree_frame.pack(fill="both", expand=True, padx=50, pady=10)

    tree = ttk.Treeview(tree_frame, columns=("ID", "User", "Pass", "Rol"), show="headings", height=8)
    for col in ("ID", "User", "Pass", "Rol"): 
        tree.heading(col, text=col)
        tree.column(col, anchor="center")
    tree.column("ID", width=50)
    tree.pack(side="left", fill="both", expand=True)

    def refrescar():
        """ Actualizo la tabla consultando la base de datos SQLite. """
        for i in tree.get_children(): tree.delete(i)
        try:
            conn = sqlite3.connect(RUTA_DB) 
            cursor = conn.cursor()
            cursor.execute("SELECT id, usuario, contrasena, rol FROM usuarios")
            for r in cursor.fetchall():
                # Por seguridad, si no eres Super Admin, las contraseñas se ocultan con asteriscos.
                mostrar = r if es_super_admin else (r[0], r[1], "********", r[3])
                tree.insert("", "end", values=mostrar)
            conn.close()
        except Exception as e:
            messagebox.showerror("Error de Datos", f"No se pudo leer la base de datos: {e}")

    def guardar():
        """ Inserto un nuevo usuario o actualizo uno existente si el nombre coincide. """
        u, p, r = ent_user.get(), ent_pass.get(), cmb_rol.get()
        if not u or not p: return
        try:
            conn = sqlite3.connect(RUTA_DB) 
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO usuarios (usuario, contrasena, rol) VALUES (?, ?, ?)", (u, p, r))
            conn.commit()
            conn.close()
            ent_user.delete(0, "end"); ent_pass.delete(0, "end")
            refrescar()
            messagebox.showinfo("Éxito", "Usuario actualizado correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

    btn_frame = tk.Frame(frame_main, bg="#1a1a1a")
    btn_frame.pack(pady=20)

    tk.Button(btn_frame, text="GUARDAR CAMBIOS", command=guardar, bg="#d4af37", font=("Arial", 10, "bold"), width=25).pack(side="left", padx=10)
    
    # El botón de eliminar solo está activo para el Super Administrador.
    btn_borrar = tk.Button(btn_frame, text="ELIMINAR", command=lambda: None, bg="#770000", fg="white", font=("Arial", 10, "bold"), width=15)
    btn_borrar.pack(side="left", padx=10)
    if not es_super_admin: btn_borrar.config(state="disabled")

    tk.Button(frame_main, text="VOLVER AL MENÚ", command=volver_callback, bg="#444444", fg="white", font=("Arial", 10, "bold"), width=20).pack(pady=20)

    refrescar()
