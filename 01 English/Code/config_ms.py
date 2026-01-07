import fdb
import base64

# In production, these point to the Microsip ERP server.
SERVER_IP = '127.0.0.1'
DB_PATH = r'C:\ERP_Data\DATABASE.FDB'

# Obfuscated credential for demonstration purposes
HIDDEN_KEY = "ZGVtbzEyMw==" # 'demo123' in base64

def connect():
    """
    Establishes connection with the Firebird database.
    Returns connection object or None if it fails.
    """
    try:
        # Security decoding to protect credentials
        real_password = base64.b64decode(HIDDEN_KEY).decode('utf-8')
        
        return fdb.connect(
            host=SERVER_IP,
            database=DB_PATH,
            user='SYSDBA',
            password=real_password,
            charset='WIN1252'
        )
    except Exception as e:
        return None
