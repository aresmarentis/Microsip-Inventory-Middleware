import sqlite3

def crear_base_datos_local():
    # Decidí usar SQLite para la gestión de usuarios locales porque es ligero,
    # no requiere servidor y facilita la portabilidad del sistema.
    conexion = sqlite3.connect('usuarios.db')
    cursor = conexion.cursor()
    
    try:
        # Aquí defino la estructura de la tabla de usuarios.
        # Utilicé restricciones como NOT NULL y UNIQUE para asegurar la integridad de los datos.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT NOT NULL UNIQUE,
                contrasena TEXT NOT NULL,
                rol TEXT NOT NULL
            )
        """)
        
        # Para que el proyecto sea "Plug & Play" en mi portafolio, agrego un usuario 
        # administrador por defecto. Así, cualquier persona puede probar el sistema de inmediato.
        cursor.execute("""
            INSERT OR IGNORE INTO usuarios (usuario, contrasena, rol) 
            VALUES ('admin', '1234', 'ADMINISTRADOR')
        """)
        
        conexion.commit()
        print("¡Base de datos local 'usuarios.db' creada con éxito!")
        
    except Exception as e:
        # Implementé este manejo de excepciones para detectar errores durante la creación
        # de la base de datos y evitar que la aplicación se detenga inesperadamente.
        print(f"Error al crear la base local: {e}")
    finally:
        # Siempre cierro la conexión para liberar recursos de memoria.
        conexion.close()

if __name__ == "__main__":
    crear_base_datos_local()
