import streamlit as st

from database.db import get_categories
from database.db import insert_movement

st.title("Registrar Gasto")

categorias = get_categories("Gasto")

opciones = {
    nombre: id_categoria
    for id_categoria, nombre in categorias
}

descripcion = st.text_input(
    "Descripción"
)

monto = st.number_input(
    "Monto",
    min_value=0.0,
    step=1.0
)

fecha = st.date_input(
    "Fecha"
)

categoria_nombre = st.selectbox(
    "Categoría",
    opciones.keys()
)

if st.button("Guardar Gasto"):

    if descripcion.strip() == "":
        st.error("La descripción es obligatoria")

    elif monto <= 0:
        st.error("El monto debe ser mayor que cero")

    else:

        categoria_id = opciones[categoria_nombre]

        insert_movement(
            descripcion,
            monto,
            fecha,
            "Gasto",
            categoria_id
        )

        st.success("Gasto registrado correctamente")