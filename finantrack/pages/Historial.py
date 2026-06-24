import streamlit as st
import pandas as pd
from datetime import date, timedelta, datetime

from database.db import (
    get_movements,
    get_categories_names,
    get_categories,
    get_movement_by_id,
    update_movement,
    delete_movement
)

st.title("Historial de Movimientos")

# ----------------------------------
# Estado de edición
# ----------------------------------

if "editing_id" not in st.session_state:
    st.session_state.editing_id = None

# ----------------------------------
# Cargar movimientos
# ----------------------------------

movimientos = get_movements()

df = pd.DataFrame(
    movimientos,
    columns=[
        "ID",
        "Descripción",
        "Monto",
        "Fecha",
        "Tipo",
        "Categoría"
    ]
)

# ----------------------------------
# Filtros de período
# ----------------------------------

st.subheader("Filtros")

periodo = st.selectbox(
    "Periodo",
    [
        "Últimos 7 días",
        "Últimos 30 días",
        "Últimos 90 días",
        "Personalizado"
    ]
)

if periodo == "Últimos 7 días":

    fecha_fin = date.today()
    fecha_inicio = fecha_fin - timedelta(days=7)

elif periodo == "Últimos 30 días":

    fecha_fin = date.today()
    fecha_inicio = fecha_fin - timedelta(days=30)

elif periodo == "Últimos 90 días":

    fecha_fin = date.today()
    fecha_inicio = fecha_fin - timedelta(days=90)

else:

    col1, col2 = st.columns(2)

    with col1:

        fecha_inicio = st.date_input(
            "Fecha inicial",
            value=date.today().replace(day=1)
        )

    with col2:

        fecha_fin = st.date_input(
            "Fecha final",
            value=date.today()
        )

# Validar fechas ANTES de filtrar

if fecha_inicio > fecha_fin:

    st.error(
        "La fecha inicial no puede ser mayor que la fecha final."
    )

    st.stop()

st.info(
    f"Mostrando movimientos desde {fecha_inicio} hasta {fecha_fin}"
)

# ----------------------------------
# Filtrar por período
# ----------------------------------

df["Fecha"] = pd.to_datetime(df["Fecha"])

df = df[
    (df["Fecha"] >= pd.Timestamp(fecha_inicio))
    &
    (df["Fecha"] <= pd.Timestamp(fecha_fin))
]

df["Fecha"] = df["Fecha"].dt.strftime(
    "%Y-%m-%d"
)

# ----------------------------------
# Filtros adicionales
# ----------------------------------

col1, col2 = st.columns(2)

with col1:

    tipo = st.selectbox(
        "Filtrar por tipo",
        ["Todos", "Ingreso", "Gasto"]
    )

with col2:

    categorias = ["Todas"] + get_categories_names()

    categoria = st.selectbox(
        "Filtrar por categoría",
        categorias
    )

col1, col2 = st.columns(2)

with col1:

    monto_min = st.number_input(
        "Monto mínimo",
        min_value=0.0,
        value=0.0
    )

with col2:

    monto_max = st.number_input(
        "Monto máximo",
        min_value=0.0,
        value=0.0
    )

# ----------------------------------
# Aplicar filtros
# ----------------------------------

if tipo != "Todos":
    df = df[df["Tipo"] == tipo]

if categoria != "Todas":
    df = df[df["Categoría"] == categoria]

df = df[df["Monto"] >= monto_min]

if monto_max > 0:
    df = df[df["Monto"] <= monto_max]

# ----------------------------------
# Encabezados
# ----------------------------------

c1, c2, c3, c4, c5, c6, c7 = st.columns(
    [1, 3, 2, 2, 2, 2, 3]
)

c1.markdown("**ID**")
c2.markdown("**Descripción**")
c3.markdown("**Monto**")
c4.markdown("**Fecha**")
c5.markdown("**Tipo**")
c6.markdown("**Categoría**")
c7.markdown("**Acciones**")

st.divider()

# ----------------------------------
# Tabla CRUD
# ----------------------------------

for _, row in df.iterrows():

    movimiento_id = int(row["ID"])

    # ==============================
    # FILA NORMAL
    # ==============================

    if st.session_state.editing_id != movimiento_id:

        c1, c2, c3, c4, c5, c6, c7 = st.columns(
            [1, 3, 2, 2, 2, 2, 3]
        )

        c1.write(row["ID"])
        c2.write(row["Descripción"])

        if row["Tipo"] == "Ingreso":
            c3.success(f"${row['Monto']:,.2f}")
        else:
            c3.error(f"${row['Monto']:,.2f}")

        c4.write(row["Fecha"])
        c5.write(row["Tipo"])
        c6.write(row["Categoría"])

        with c7:

            btn1, btn2 = st.columns(2)

            with btn1:

                if st.button(
                    "Editar",
                    key=f"edit_{movimiento_id}"
                ):
                    st.session_state.editing_id = movimiento_id
                    st.rerun()

            with btn2:

                if st.button(
                    "Eliminar",
                    key=f"delete_{movimiento_id}"
                ):

                    delete_movement(
                        movimiento_id
                    )

                    st.success(
                        "Movimiento eliminado."
                    )

                    st.rerun()

    # ==============================
    # FILA EN EDICIÓN
    # ==============================

    else:

        movimiento = get_movement_by_id(
            movimiento_id
        )

        (
            _id,
            descripcion_actual,
            monto_actual,
            fecha_actual,
            tipo_actual,
            categoria_actual
        ) = movimiento

        categorias_tipo = get_categories(
            tipo_actual
        )

        categorias_dict = {
            nombre: id_categoria
            for id_categoria, nombre
            in categorias_tipo
        }

        categoria_actual_nombre = next(
            nombre
            for nombre, id_cat
            in categorias_dict.items()
            if id_cat == categoria_actual
        )

        c1, c2, c3, c4, c5, c6, c7 = st.columns(
            [1, 3, 2, 2, 2, 2, 4]
        )

        c1.write(movimiento_id)

        descripcion = c2.text_input(
            "",
            value=descripcion_actual,
            key=f"desc_{movimiento_id}"
        )

        monto = c3.number_input(
            "",
            min_value=0.0,
            value=float(monto_actual),
            key=f"monto_{movimiento_id}"
        )

        fecha = c4.date_input(
            "",
            value=datetime.strptime(
                fecha_actual,
                "%Y-%m-%d"
            ).date(),
            key=f"fecha_{movimiento_id}"
        )

        c5.write(tipo_actual)

        categoria_nombre = c6.selectbox(
            "",
            list(categorias_dict.keys()),
            index=list(
                categorias_dict.keys()
            ).index(
                categoria_actual_nombre
            ),
            key=f"cat_{movimiento_id}"
        )

        with c7:

            btn1, btn2 = st.columns(2)

            with btn1:

                if st.button(
                    "Guardar",
                    key=f"save_{movimiento_id}"
                ):

                    categoria_id = categorias_dict[
                        categoria_nombre
                    ]

                    update_movement(
                        movimiento_id,
                        descripcion,
                        monto,
                        fecha,
                        categoria_id
                    )

                    st.session_state.editing_id = None

                    st.success(
                        "Movimiento actualizado."
                    )

                    st.rerun()

            with btn2:

                if st.button(
                    "Cancelar",
                    key=f"cancel_{movimiento_id}"
                ):

                    st.session_state.editing_id = None

                    st.rerun()

        st.divider()

