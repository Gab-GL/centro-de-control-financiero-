# test_movements.py

from database.db import get_connection

conn = get_connection()

cursor = conn.cursor()

cursor.execute("""
SELECT *
FROM movimientos
""")

for fila in cursor.fetchall():
    print(fila)

conn.close()