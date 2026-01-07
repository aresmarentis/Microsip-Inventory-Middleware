import sqlite3

def create_local_database():
    # I chose SQLite for local user management because it is lightweight,
    # serverless, and makes the system much more portable.
    connection = sqlite3.connect('users.db')
    cursor = connection.cursor()
    
    try:
        # Here I define the user table structure.
        # I used constraints like NOT NULL and UNIQUE to ensure data integrity.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        """)
        
        # To make the project "Plug & Play" for my portfolio, I added a default
        # admin user. This way, anyone can test the system immediately.
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, password, role) 
            VALUES ('admin', '1234', 'ADMINISTRATOR')
        """)
        
        connection.commit()
        print("Local database 'users.db' created successfully!")
        
    except Exception as e:
        # I implemented this exception handling to catch errors during database 
        # creation and prevent the application from crashing.
        print(f"Error creating local database: {e}")
    finally:
        # I always close the connection to free up system resources.
        connection.close()

if __name__ == "__main__":
    create_local_database()
