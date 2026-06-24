from database.db import get_connection

conn = get_connection()

cursor = conn.cursor()

cursor.execute("""
SELECT * FROM categorias
""")

for categoria in cursor.fetchall():
    print(categoria)

conn.close()