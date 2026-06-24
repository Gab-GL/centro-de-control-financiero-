import sqlite3


DATABASE_NAME = "database/database.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categorias(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        tipo TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movimientos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        descripcion TEXT NOT NULL,
        monto REAL NOT NULL,
        fecha DATE NOT NULL,
        tipo TEXT NOT NULL,
        categoria_id INTEGER,
        FOREIGN KEY(categoria_id)
        REFERENCES categorias(id)
    )
    """)

    conn.commit()
    conn.close()

def insert_default_categories():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM categorias")
    total = cursor.fetchone()[0]

    if total == 0:

        categorias = [
            ("Beca", "Ingreso"),
            ("Trabajo", "Ingreso"),
            ("Negocio", "Ingreso"),
            ("Otros Ingresos", "Ingreso"),

            ("Alimentación", "Gasto"),
            ("Transporte", "Gasto"),
            ("Educación", "Gasto"),
            ("Vivienda", "Gasto"),
            ("Salud", "Gasto"),
            ("Entretenimiento", "Gasto"),
            ("Servicios", "Gasto"),
            ("Otros Gastos", "Gasto")
        ]

        cursor.executemany("""
        INSERT INTO categorias(nombre, tipo)
        VALUES (?, ?)
        """, categorias)

    conn.commit()
    conn.close()

def get_categories(tipo):
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT id, nombre
    FROM categorias
    WHERE tipo = ?
    """, (tipo,))

    categorias = cursor.fetchall()

    conn.close()

    return categorias

def insert_movement(
    descripcion,
    monto,
    fecha,
    tipo,
    categoria_id
):
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO movimientos(
        descripcion,
        monto,
        fecha,
        tipo,
        categoria_id
    )
    VALUES (?, ?, ?, ?, ?)
    """,
    (
        descripcion,
        monto,
        fecha,
        tipo,
        categoria_id
    ))

    conn.commit()
    conn.close()

def get_movements():
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        m.id,
        m.descripcion,
        m.monto,
        m.fecha,
        m.tipo,
        c.nombre
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    ORDER BY m.fecha DESC
    """)

    movimientos = cursor.fetchall()

    conn.close()

    return movimientos

def get_categories_names():
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT nombre
    FROM categorias
    ORDER BY nombre
    """)

    categorias = [fila[0] for fila in cursor.fetchall()]

    conn.close()

    return categorias

def get_total_income():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COALESCE(SUM(monto), 0)
    FROM movimientos
    WHERE tipo = 'Ingreso'
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total

def get_total_expenses():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COALESCE(SUM(monto), 0)
    FROM movimientos
    WHERE tipo = 'Gasto'
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total


def get_total_movements():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COUNT(*)
    FROM movimientos
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total


def get_last_movements(limit=10):
    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        m.descripcion,
        m.monto,
        m.fecha,
        m.tipo,
        c.nombre
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    ORDER BY m.fecha DESC, m.id DESC
    LIMIT ?
    """, (limit,))

    movimientos = cursor.fetchall()

    conn.close()

    return movimientos


def get_expenses_by_category():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        c.nombre,
        SUM(m.monto)
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    WHERE m.tipo = 'Gasto'
    GROUP BY c.nombre
    ORDER BY SUM(m.monto) DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_income_vs_expenses():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        tipo,
        SUM(monto)
    FROM movimientos
    GROUP BY tipo
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_monthly_evolution():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        strftime('%Y-%m', fecha) AS mes,
        SUM(monto)
    FROM movimientos
    GROUP BY mes
    ORDER BY mes
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_monthly_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        strftime('%Y-%m', fecha) AS mes,
        tipo,
        SUM(monto)
    FROM movimientos
    GROUP BY mes, tipo
    ORDER BY mes
    """)

    data = cursor.fetchall()

    conn.close()

    return data

def get_expenses_by_category_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        c.nombre,
        SUM(m.monto)
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    WHERE m.tipo = 'Gasto'
      AND m.fecha BETWEEN ? AND ?
    GROUP BY c.nombre
    ORDER BY SUM(m.monto) DESC
    """, (fecha_inicio, fecha_fin))

    data = cursor.fetchall()

    conn.close()

    return data


def get_income_vs_expenses_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        tipo,
        SUM(monto)
    FROM movimientos
    WHERE fecha BETWEEN ? AND ?
    GROUP BY tipo
    """, (fecha_inicio, fecha_fin))

    data = cursor.fetchall()

    conn.close()

    return data


def get_monthly_summary_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        strftime('%Y-%m', fecha) AS mes,
        tipo,
        SUM(monto)
    FROM movimientos
    WHERE fecha BETWEEN ? AND ?
    GROUP BY mes, tipo
    ORDER BY mes
    """, (fecha_inicio, fecha_fin))

    data = cursor.fetchall()

    conn.close()

    return data


def get_income_by_category_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        c.nombre,
        SUM(m.monto)
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    WHERE m.tipo = 'Ingreso'
      AND m.fecha BETWEEN ? AND ?
    GROUP BY c.nombre
    ORDER BY SUM(m.monto) DESC
    """, (fecha_inicio, fecha_fin))

    data = cursor.fetchall()

    conn.close()

    return data

def update_movement(
    id_movimiento,
    descripcion,
    monto,
    fecha,
    categoria_id
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE movimientos
    SET descripcion = ?,
        monto = ?,
        fecha = ?,
        categoria_id = ?
    WHERE id = ?
    """,
    (
        descripcion,
        monto,
        fecha,
        categoria_id,
        id_movimiento
    ))

    conn.commit()
    conn.close()

def delete_movement(id_movimiento):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM movimientos
    WHERE id = ?
    """, (id_movimiento,))

    conn.commit()
    conn.close()


def get_top_expenses(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        descripcion,
        monto
    FROM movimientos
    WHERE tipo = 'Gasto'
      AND fecha BETWEEN ? AND ?
    ORDER BY monto DESC
    LIMIT 5
    """, (fecha_inicio, fecha_fin))

    data = cursor.fetchall()

    conn.close()

    return data

def get_top_expense_categories(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        c.nombre,
        SUM(m.monto) as total
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    WHERE m.tipo = 'Gasto'
      AND m.fecha BETWEEN ? AND ?
    GROUP BY c.nombre
    ORDER BY total DESC
    LIMIT 5
    """, (fecha_inicio, fecha_fin))

    data = cursor.fetchall()

    conn.close()

    return data

def get_average_daily_expense(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT COALESCE(SUM(monto),0)
    FROM movimientos
    WHERE tipo='Gasto'
      AND fecha BETWEEN ? AND ?
    """, (fecha_inicio, fecha_fin))

    total = cursor.fetchone()[0]

    conn.close()

    dias = (fecha_fin - fecha_inicio).days + 1

    return total / dias if dias > 0 else 0


def get_average_monthly_expense(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        AVG(total_mes)
    FROM (
        SELECT
            SUM(monto) AS total_mes
        FROM movimientos
        WHERE tipo='Gasto'
          AND fecha BETWEEN ? AND ?
        GROUP BY strftime('%Y-%m', fecha)
    )
    """, (fecha_inicio, fecha_fin))

    promedio = cursor.fetchone()[0]

    conn.close()

    return promedio if promedio else 0

def get_month_highest_expense(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        strftime('%Y-%m', fecha) AS mes,
        SUM(monto) AS total
    FROM movimientos
    WHERE tipo='Gasto'
      AND fecha BETWEEN ? AND ?
    GROUP BY mes
    ORDER BY total DESC
    LIMIT 1
    """, (fecha_inicio, fecha_fin))

    resultado = cursor.fetchone()

    conn.close()

    return resultado

def get_month_highest_income(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        strftime('%Y-%m', fecha) AS mes,
        SUM(monto) AS total
    FROM movimientos
    WHERE tipo='Ingreso'
      AND fecha BETWEEN ? AND ?
    GROUP BY mes
    ORDER BY total DESC
    LIMIT 1
    """, (fecha_inicio, fecha_fin))

    resultado = cursor.fetchone()

    conn.close()

    return resultado

def get_movement_by_id(id_movimiento):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        id,
        descripcion,
        monto,
        fecha,
        tipo,
        categoria_id
    FROM movimientos
    WHERE id = ?
    """, (id_movimiento,))

    movimiento = cursor.fetchone()

    conn.close()

    return movimiento

def get_expense_evolution(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        fecha,
        SUM(monto)
    FROM movimientos
    WHERE tipo = 'Gasto'
      AND fecha BETWEEN ? AND ?
    GROUP BY fecha
    ORDER BY fecha
    """, (
        fecha_inicio,
        fecha_fin
    ))

    data = cursor.fetchall()

    conn.close()

    return data


def get_expense_evolution_by_category(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        strftime('%Y-%m', m.fecha) AS mes,
        c.nombre AS categoria,
        SUM(m.monto) AS total
    FROM movimientos m
    INNER JOIN categorias c
        ON m.categoria_id = c.id
    WHERE m.tipo = 'Gasto'
      AND m.fecha BETWEEN ? AND ?
    GROUP BY
        mes,
        categoria
    ORDER BY
        mes,
        categoria
    """, (
        fecha_inicio,
        fecha_fin
    ))

    datos = cursor.fetchall()

    conn.close()

    return datos

def get_total_income_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    if fecha_inicio is None:

        cursor.execute("""
            SELECT COALESCE(
                SUM(monto),
                0
            )
            FROM movimientos
            WHERE tipo='Ingreso'
        """)

    else:

        cursor.execute("""
            SELECT COALESCE(
                SUM(monto),
                0
            )
            FROM movimientos
            WHERE tipo='Ingreso'
            AND fecha BETWEEN ? AND ?
        """, (
            fecha_inicio,
            fecha_fin
        ))

    total = cursor.fetchone()[0]

    conn.close()

    return total

def get_total_expenses_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    if fecha_inicio is None:

        cursor.execute("""
            SELECT COALESCE(
                SUM(monto),
                0
            )
            FROM movimientos
            WHERE tipo = 'Gasto'
        """)

    else:

        cursor.execute("""
            SELECT COALESCE(
                SUM(monto),
                0
            )
            FROM movimientos
            WHERE tipo = 'Gasto'
              AND fecha BETWEEN ? AND ?
        """, (
            fecha_inicio,
            fecha_fin
        ))

    total = cursor.fetchone()[0]

    conn.close()

    return total

def get_total_movements_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    if fecha_inicio is None:

        cursor.execute("""
            SELECT COUNT(*)
            FROM movimientos
        """)

    else:

        cursor.execute("""
            SELECT COUNT(*)
            FROM movimientos
            WHERE fecha BETWEEN ? AND ?
        """, (
            fecha_inicio,
            fecha_fin
        ))

    total = cursor.fetchone()[0]

    conn.close()

    return total


def get_last_movements_period(
    fecha_inicio,
    fecha_fin
):
    conn = get_connection()
    cursor = conn.cursor()

    if fecha_inicio is None:

        cursor.execute("""
            SELECT
                m.descripcion,
                m.monto,
                m.fecha,
                m.tipo,
                c.nombre
            FROM movimientos m
            INNER JOIN categorias c
                ON m.categoria_id = c.id
            ORDER BY m.fecha DESC
            LIMIT 10
        """)

    else:

        cursor.execute("""
            SELECT
                m.descripcion,
                m.monto,
                m.fecha,
                m.tipo,
                c.nombre
            FROM movimientos m
            INNER JOIN categorias c
                ON m.categoria_id = c.id
            WHERE m.fecha BETWEEN ? AND ?
            ORDER BY m.fecha DESC
            LIMIT 15
        """, (
            fecha_inicio,
            fecha_fin
        ))

    movimientos = cursor.fetchall()

    conn.close()

    return movimientos