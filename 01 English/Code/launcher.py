import ctypes
import sys
import traceback
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import os

# Set a unique AppUserModelID so Windows treats this as a standalone 
# application instead of a generic Python script.
myappid = 'portfolio.warehouse_system.v1'
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

def launch():
    """ 
    I designed this launcher to separate the executable from the business logic.
    This allows me to update the system on the server without having to 
    reinstall the software on every worker's computer.
    """
    # In production, this path points to the shared server folder.
    # For the portfolio, I'm using a local relative path.
    app_path = os.path.dirname(__file__)

    try:
        # Inserting the path into sys.path so Python can import 
        # modules from the centralized folder.
        if app_path not in sys.path:
            sys.path.insert(0, app_path)

        import main_menu
        main_menu.main()

    except Exception:
        # I implemented an automatic logging system. If the app fails,
        # the error is saved to a log file for further analysis.
        error_detail = traceback.format_exc()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            log_path = os.path.join(app_path, "logs")
            os.makedirs(log_path, exist_ok=True)

            with open(
                os.path.join(log_path, "errors.log"),
                "a",
                encoding="utf-8"
            ) as f:
                f.write(f"\n[{timestamp}]\n{error_detail}\n")
        except:
            pass  

        # User-friendly feedback for critical start-up errors.
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Startup Error",
            "Could not connect to the Application Server.\n\n"
            "The incident has been logged for technical review."
        )

if __name__ == "__main__":
    launch()
