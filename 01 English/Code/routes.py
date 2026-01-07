import os

# I defined the base path as the current directory to make the system portable,
# ensuring it works on any computer without needing network path configurations.
BASE_PATH = os.path.dirname(__file__)

# I centralized the location of all data files (CSV) here.
# I chose CSV files for this module to enable quick reading 
# and easy backups of the warehouse history.
DB_FILE = os.path.join(BASE_PATH, "warehouse_history.csv")

# Control lists that populate the system's dropdown menus.
# Organizing them this way allows administrators to update catalogs easily.
FILE_WORKERS = os.path.join(BASE_PATH, "workers_list.csv")
FILE_USERS = os.path.join(BASE_PATH, "system_users.csv")

# Files where I store the active projects list and the material catalog.
FILE_PROJECTS = os.path.join(BASE_PATH, "projects_list.csv")
FILE_MATERIALS = os.path.join(BASE_PATH, "materials_list.csv")
