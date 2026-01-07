import os

# Definí la ruta base como el directorio actual para que el sistema sea portátil
# y funcione en cualquier computadora sin necesidad de configurar rutas de red.
RUTA_BASE = os.path.dirname(__file__) 

# Aquí centralicé la ubicación de todos mis archivos de datos (CSV).
# Decidí usar archivos CSV para este módulo para facilitar la lectura rápida
# y el respaldo de la información del historial.
ARCHIVO_DB = os.path.join(RUTA_BASE, "historial_almacen.csv")

# Listas de control que alimentan los menús desplegables del sistema.
# Mantenlo así permite que el administrador actualice catálogos fácilmente.
FILE_TRABAJADORES = os.path.join(RUTA_BASE, "lista_trabajadores.csv")
# No sirve de mucho ya que hice una base de datos para encargarme de los logins
# Fue creada en fase beta
FILE_USUARIOS = os.path.join(RUTA_BASE, "usuarios_sistema.csv")

# Archivos donde guardo la relación de proyectos activos y el catálogo de materiales.
FILE_PROYECTOS = os.path.join(RUTA_BASE, "lista_proyectos.csv")
FILE_MATERIALES = os.path.join(RUTA_BASE, "lista_materiales.csv")
