import fdb
import base64

# En producción, estos valores apuntan al servidor del ERP Microsip.
IP_SERVIDOR = '127.0.0.1'
RUTA_DB = r'C:\ERP_Datos\DATABASE.FDB'

# Credencial ofuscada para demostración
CLAVE_OCULTA = "ZGVtbzEyMw==" # 'demo123' en base64

def conectar():
    """
    Establece la conexión con la base de datos Firebird.
    Retorna el objeto de conexión o None si falla.
    """
    try:
        # Decodificación de seguridad para proteger credenciales
        password_real = base64.b64decode(CLAVE_OCULTA).decode('utf-8')
        
        return fdb.connect(
            host=IP_SERVIDOR,
            database=RUTA_DB,
            user='SYSDBA',
            password=password_real,
            charset='WIN1252'
        )
    except Exception as e:
        return None
