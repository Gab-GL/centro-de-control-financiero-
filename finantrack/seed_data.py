from database.db import get_connection
from datetime import date, timedelta
import random

conn = get_connection()
cursor = conn.cursor()

cursor.execute("DELETE FROM movimientos")

conn.commit()
conn.close()

conn = get_connection()
cursor = conn.cursor()

ingresos = [
    ("Beca CONAHCYT", 3500, 1),
    ("Beca Universitaria", 2500, 1),
    ("Trabajo Medio Tiempo", 4500, 2),
    ("Freelance", 1800, 2),
    ("Venta de Artículos", 1200, 3),
    ("Apoyo Familiar", 2000, 4),
    ("Tutorías", 800, 2),
]

gastos = [
    ("Desayuno", 80, 5),
    ("Comida", 150, 5),
    ("Cena", 120, 5),
    ("Supermercado", 650, 5),

    ("Metro", 5, 6),
    ("Metrobús", 6, 6),
    ("Uber", 120, 6),
    ("Gasolina", 700, 6),

    ("Libros", 450, 7),
    ("Copias", 50, 7),
    ("Curso Online", 300, 7),
    ("Material Escolar", 250, 7),

    ("Renta", 3500, 8),
    ("Internet", 500, 8),

    ("Consulta Médica", 600, 9),
    ("Medicamentos", 350, 9),

    ("Cine", 180, 10),
    ("Netflix", 219, 10),
    ("Spotify", 129, 10),
    ("Videojuegos", 800, 10),

    ("Luz", 400, 11),
    ("Agua", 250, 11),
    ("Teléfono", 300, 11),

    ("Otros", 100, 12)
]

for _ in range(500):

    fecha = (
        date.today()
        - timedelta(days=random.randint(0, 365))
    )

    if random.random() < 0.25:

        descripcion, monto_base, categoria = random.choice(
            ingresos
        )

        monto = monto_base + random.randint(
            -200,
            1000
        )

        tipo = "Ingreso"

    else:

        descripcion, monto_base, categoria = random.choice(
            gastos
        )

        monto = monto_base + random.randint(
            -30,
            150
        )

        if monto < 1:
            monto = 1

        tipo = "Gasto"

    cursor.execute("""
        INSERT INTO movimientos(
            descripcion,
            monto,
            fecha,
            tipo,
            categoria_id
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        descripcion,
        monto,
        fecha,
        tipo,
        categoria
    ))

conn.commit()
conn.close()

print("500 movimientos generados correctamente")