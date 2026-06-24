from database.db import create_tables
from database.db import insert_default_categories

create_tables()
insert_default_categories()

print("Base de datos creada correctamente")