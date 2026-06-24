import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, timedelta

from database.db import (
    get_expenses_by_category_period,
    get_income_by_category_period,
    get_income_vs_expenses_period,
    get_monthly_summary_period,
    get_top_expenses,
    get_top_expense_categories,
    get_average_daily_expense,
    get_average_monthly_expense,
    get_month_highest_expense,
    get_month_highest_income,
    get_top_expense_categories,
    get_expense_evolution,
    get_expense_evolution_by_category
)

st.title("Reportes Financieros")

# -----------------------------
# Selección de período
# -----------------------------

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

if fecha_inicio > fecha_fin:
    st.error(
        "La fecha inicial no puede ser mayor que la fecha final."
    )
    st.stop()

st.info(
    f"Mostrando información desde {fecha_inicio} hasta {fecha_fin}"
)

# -----------------------------
# Obtención de datos
# -----------------------------

gastos_categoria = get_expenses_by_category_period(
    fecha_inicio,
    fecha_fin
)

ingresos_categoria = get_income_by_category_period(
    fecha_inicio,
    fecha_fin
)

df_gastos = pd.DataFrame(
    gastos_categoria,
    columns=["Categoria", "Monto"]
)

df_ingresos = pd.DataFrame(
    ingresos_categoria,
    columns=["Categoria", "Monto"]
)

# -----------------------------
# Gráficas de pastel
# -----------------------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("Gastos por Categoría")

    if not df_gastos.empty:

        fig = px.pie(
            df_gastos,
            names="Categoria",
            values="Monto",
            title="Distribución de Gastos"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:
        st.info(
            "No existen gastos registrados."
        )

with col2:

    st.subheader("Ingresos por Categoría")

    if not df_ingresos.empty:

        fig = px.pie(
            df_ingresos,
            names="Categoria",
            values="Monto",
            title="Distribución de Ingresos"
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:
        st.info(
            "No existen ingresos registrados."
        )


# -----------------------------
# Resumen del período
# -----------------------------

total_ingresos = (
    df_ingresos["Monto"].sum()
    if not df_ingresos.empty
    else 0
)

total_gastos = (
    df_gastos["Monto"].sum()
    if not df_gastos.empty
    else 0
)

balance = total_ingresos - total_gastos

st.subheader("Resumen del Período")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Ingresos",
        f"${total_ingresos:,.2f}"
    )

with col2:
    st.metric(
        "Total Gastos",
        f"${total_gastos:,.2f}"
    )

with col3:
    st.metric(
        "Balance",
        f"${balance:,.2f}"
    )

if balance > 0:
    st.success(
        f"Balance positivo de ${balance:,.2f}"
    )

elif balance < 0:
    st.error(
        f"Balance negativo de ${abs(balance):,.2f}"
    )

else:
    st.warning(
        "Los ingresos y gastos están equilibrados."
    )

# -----------------------------
# Ingresos vs Gastos
# -----------------------------

ingresos_gastos = get_income_vs_expenses_period(
    fecha_inicio,
    fecha_fin
)

df_balance = pd.DataFrame(
    ingresos_gastos,
    columns=[
        "Tipo",
        "Monto"
    ]
)

st.subheader("Ingresos vs Gastos")

if not df_balance.empty:

    fig = px.bar(
        df_balance,
        x="Tipo",
        y="Monto",
        text_auto=True,
        title="Comparación de Ingresos y Gastos"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

else:
    st.info(
        "No existen movimientos para el período seleccionado."
    )

# -----------------------------
# Evolución mensual
# -----------------------------

resumen = get_monthly_summary_period(
    fecha_inicio,
    fecha_fin
)

df_resumen = pd.DataFrame(
    resumen,
    columns=[
        "Mes",
        "Tipo",
        "Monto"
    ]
)

st.subheader("Evolución Financiera")

if not df_resumen.empty:

    fig = px.line(
        df_resumen,
        x="Mes",
        y="Monto",
        color="Tipo",
        markers=True,
        title="Evolución de Ingresos y Gastos"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

else:
    st.info(
        "No existen datos para mostrar."
    )

top_gastos = get_top_expenses(
    fecha_inicio,
    fecha_fin
)

df_top_gastos = pd.DataFrame(
    top_gastos,
    columns=[
        "Descripción",
        "Monto"
    ]
)



#-------------------------------------
gastos_evolucion = get_expense_evolution_by_category(
    fecha_inicio,
    fecha_fin
)

df_gastos_evolucion = pd.DataFrame(
    gastos_evolucion,
    columns=[
        "Mes",
        "Categoría",
        "Monto"
    ]
)

# -----------------------------
# Evolución de gastos por categoría
# -----------------------------

st.subheader(
    "Evolución de Gastos por Categoría"
)

if not df_gastos_evolucion.empty:

    fig = px.line(
        df_gastos_evolucion,
        x="Mes",
        y="Monto",
        color="Categoría",
        markers=True,
        title="Comportamiento de los Gastos por Categoría"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

else:

    st.info(
        "No existen gastos para mostrar en el período seleccionado."
    )


#-----------------------













st.subheader("Top 5 Gastos Más Altos")

if not df_top_gastos.empty:

    fig = px.bar(
        df_top_gastos,
        x="Monto",
        y="Descripción",
        orientation="h",
        text_auto=True
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

else:
    st.info(
        "No existen gastos registrados en el período seleccionado."
    )

fig.update_layout(
    yaxis=dict(
        categoryorder="total ascending"
    )
)

top_categorias = get_top_expense_categories(
    fecha_inicio,
    fecha_fin
)

df_top_categorias = pd.DataFrame(
    top_categorias,
    columns=[
        "Categoría",
        "Monto"
    ]
)

st.subheader("Categorías con Mayor Gasto")

if not df_top_categorias.empty:

    fig = px.bar(
        df_top_categorias,
        x="Monto",
        y="Categoría",
        orientation="h",
        text_auto=True
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )
# -----------------------------
# Indicadores financieros
# -----------------------------

promedio_diario = get_average_daily_expense(
    fecha_inicio,
    fecha_fin
)

promedio_mensual = get_average_monthly_expense(
    fecha_inicio,
    fecha_fin
)

mes_gasto = get_month_highest_expense(
    fecha_inicio,
    fecha_fin
)

mes_ingreso = get_month_highest_income(
    fecha_inicio,
    fecha_fin
)

st.subheader("Indicadores Financieros")

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Promedio Diario de Gastos",
        f"${promedio_diario:,.2f}"
    )

with col2:

    st.metric(
        "Promedio Mensual de Gastos",
        f"${promedio_mensual:,.2f}"
    )

# -----------------------------
# Meses destacados
# -----------------------------

st.subheader("Meses Destacados")

col1, col2 = st.columns(2)

with col1:

    if mes_ingreso:

        st.metric(
            "Mes con Mayor Ingreso",
            mes_ingreso[0],
            f"${mes_ingreso[1]:,.2f}"
        )

    else:

        st.info(
            "No existen ingresos en el período."
        )

with col2:

    if mes_gasto:

        st.metric(
            "Mes con Mayor Gasto",
            mes_gasto[0],
            f"${mes_gasto[1]:,.2f}"
        )

    else:

        st.info(
            "No existen gastos en el período."
        )