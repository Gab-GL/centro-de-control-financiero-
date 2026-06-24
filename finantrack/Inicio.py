import streamlit as st
import pandas as pd

from datetime import date, timedelta

from database.db import (
    get_total_income_period,
    get_total_expenses_period,
    get_total_movements_period,
    get_last_movements_period
)

st.set_page_config(
    page_title="FinanData",
    layout="wide"
)

st.title("FinanData")

st.subheader(
    "Sistema de Control de Gastos Personales"
)

# ----------------------------------
# Selección de período
# ----------------------------------

st.subheader("Periodo de análisis")

periodo = st.selectbox(
    "Selecciona un periodo",
    [
        "Último mes",
        "Últimos 3 meses",
        "Últimos 6 meses",
        "Último año",
        "Todo el tiempo"
    ],
    index=0
)

fecha_fin = date.today()

if periodo == "Último mes":

    fecha_inicio = fecha_fin - timedelta(days=30)

elif periodo == "Últimos 3 meses":

    fecha_inicio = fecha_fin - timedelta(days=90)

elif periodo == "Últimos 6 meses":

    fecha_inicio = fecha_fin - timedelta(days=180)

elif periodo == "Último año":

    fecha_inicio = fecha_fin - timedelta(days=365)

else:

    fecha_inicio = None

# ----------------------------------
# Información del período
# ----------------------------------

if fecha_inicio:

    st.info(
        f"Mostrando información desde {fecha_inicio} hasta {fecha_fin}"
    )

else:

    st.info(
        "Mostrando información de todo el historial."
    )

# ----------------------------------
# Métricas principales
# ----------------------------------

ingresos = get_total_income_period(
    fecha_inicio,
    fecha_fin
)

gastos = get_total_expenses_period(
    fecha_inicio,
    fecha_fin
)

movimientos = get_total_movements_period(
    fecha_inicio,
    fecha_fin
)

balance = ingresos - gastos

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "Ingresos Totales",
        f"${ingresos:,.2f}"
    )

with col2:

    st.metric(
        "Gastos Totales",
        f"${gastos:,.2f}"
    )

with col3:

    st.metric(
        "Balance",
        f"${balance:,.2f}"
    )

with col4:

    st.metric(
        "Movimientos",
        movimientos
    )

st.divider()

# ----------------------------------
# Últimos movimientos
# ----------------------------------

st.subheader("Últimos Movimientos")

ultimos = get_last_movements_period(
    fecha_inicio,
    fecha_fin
)

df = pd.DataFrame(
    ultimos,
    columns=[
        "Descripción",
        "Monto",
        "Fecha",
        "Tipo",
        "Categoría"
    ]
)

if not df.empty:

    st.dataframe(
        df,
        width="stretch"
    )

else:

    st.info(
        "No existen movimientos para el período seleccionado."
    )

st.divider()

# ----------------------------------
# Estado financiero
# ----------------------------------

if balance > 0:

    st.success(
        f"Balance positivo: ${balance:,.2f}"
    )

elif balance < 0:

    st.error(
        f"Balance negativo: ${abs(balance):,.2f}"
    )

else:

    st.warning(
        "Tus ingresos y gastos están equilibrados."
    )