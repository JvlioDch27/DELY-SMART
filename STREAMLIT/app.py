
import streamlit as st
import pandas as pd
from pathlib import Path

# =====================================
# CONFIGURACIÓN GENERAL
# =====================================

st.set_page_config(
    page_title="DELY SMART | Dashboard",
    page_icon="🍕",
    layout="wide"
)

# =====================================
# CARGA DE DATOS
# =====================================

ARCHIVO_EXCEL = Path(__file__).parent / "Pedidos_DELY_SMART.xlsx"

@st.cache_data
def cargar_pedidos():
    df = pd.read_excel(
        ARCHIVO_EXCEL,
        sheet_name="Pedidos"
    )

    df.columns = df.columns.str.strip()

    df["Total"] = pd.to_numeric(df["Total"], errors="coerce").fillna(0)
    df["Cantidad"] = pd.to_numeric(df["Cantidad"], errors="coerce").fillna(0)

    df["Estado"] = df["Estado"].astype(str).str.strip()
    df["Producto"] = df["Producto"].astype(str).str.strip()

    return df

# =====================================
# ENCABEZADO
# =====================================

st.title("🍕 DELY SMART")
st.subheader("Panel inteligente de gestión de pedidos")
st.caption("Sistema de análisis y seguimiento de pedidos de DELY PIZZA")

st.divider()

# =====================================
# VALIDACIÓN DEL ARCHIVO
# =====================================

if not ARCHIVO_EXCEL.exists():
    st.error("No se encontró el archivo Pedidos_DELY_SMART.xlsx.")
    st.stop()

try:
    df = cargar_pedidos()
except Exception as error:
    st.error(f"No se pudieron cargar los pedidos: {error}")
    st.stop()

if df.empty:
    st.warning("Todavía no existen pedidos registrados.")
    st.stop()

# =====================================
# FILTROS
# =====================================

st.sidebar.header("🔎 Filtros")

estados = sorted(df["Estado"].dropna().unique())
productos = sorted(df["Producto"].dropna().unique())

estado_seleccionado = st.sidebar.multiselect(
    "Estado del pedido",
    estados,
    default=estados
)

producto_seleccionado = st.sidebar.multiselect(
    "Producto",
    productos,
    default=productos
)

df_filtrado = df[
    df["Estado"].isin(estado_seleccionado)
    & df["Producto"].isin(producto_seleccionado)
]

# =====================================
# INDICADORES PRINCIPALES
# =====================================

st.header("📊 Indicadores generales")

total_pedidos = len(df_filtrado)
ventas_totales = df_filtrado["Total"].sum()
unidades_vendidas = df_filtrado["Cantidad"].sum()
pedidos_pendientes = df_filtrado["Estado"].str.lower().eq("pendiente").sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total de pedidos", total_pedidos)
col2.metric("Ventas registradas", f"S/ {ventas_totales:,.2f}")
col3.metric("Unidades vendidas", int(unidades_vendidas))
col4.metric("Pedidos pendientes", int(pedidos_pendientes))

st.divider()

# =====================================
# GRÁFICOS
# =====================================

st.header("📈 Análisis de pedidos")

col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("Pedidos por estado")

    pedidos_estado = (
        df_filtrado["Estado"]
        .value_counts()
        .rename_axis("Estado")
        .reset_index(name="Cantidad")
    )

    if not pedidos_estado.empty:
        st.bar_chart(
            pedidos_estado,
            x="Estado",
            y="Cantidad"
        )

with col_der:
    st.subheader("Ventas por producto")

    ventas_producto = (
        df_filtrado.groupby("Producto")["Total"]
        .sum()
        .sort_values(ascending=False)
    )

    if not ventas_producto.empty:
        st.bar_chart(ventas_producto)

# =====================================
# TABLA DE PEDIDOS
# =====================================

st.divider()
st.header("📋 Registro de pedidos")

st.dataframe(
    df_filtrado,
    use_container_width=True,
    hide_index=True
)

st.caption("DELY SMART | Panel de gestión y análisis de pedidos")
