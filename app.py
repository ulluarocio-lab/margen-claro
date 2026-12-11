import streamlit as st
import pandas as pd

from core.profitability import SaleInputs, analyze_sale


# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Margen Claro",
    page_icon="📊",
    layout="wide"
)

st.title("Margen Claro")
st.caption("Analizá tus ventas. Conocé tu rentabilidad real.")

st.markdown(
    """
    Calculá cuánto ganás realmente por cada venta y descubrí
    qué precio necesitás para alcanzar tu margen objetivo.
    """
)

# --------------------------------------------------
# DATOS DE LA VENTA
# --------------------------------------------------

st.sidebar.header("Datos de la venta")

with st.sidebar:
    sale_price = st.number_input(
        "Precio de venta ($)",
        min_value=0.0,
        value=25000.0,
        step=500.0
    )

    product_cost = st.number_input(
        "Costo del producto ($)",
        min_value=0.0,
        value=10000.0,
        step=500.0
    )

    st.divider()
    st.subheader("Costos y descuentos")

    platform_fee_pct = st.number_input(
        "Comisión de plataforma (%)",
        min_value=0.0,
        max_value=100.0,
        value=15.0,
        step=0.5
    )

    payment_fee_pct = st.number_input(
        "Cargo por pago (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.0,
        step=0.5
    )

    tax_pct = st.number_input(
        "Impuestos (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.0,
        step=0.5
    )

    shipping_cost = st.number_input(
        "Costo de envío ($)",
        min_value=0.0,
        value=0.0,
        step=100.0
    )

    packaging_cost = st.number_input(
        "Embalaje ($)",
        min_value=0.0,
        value=0.0,
        step=100.0
    )

    other_costs = st.number_input(
        "Otros costos ($)",
        min_value=0.0,
        value=0.0,
        step=100.0
    )

    st.divider()

    target_margin_pct = st.number_input(
        "Margen objetivo (%)",
        min_value=0.0,
        max_value=99.0,
        value=20.0,
        step=1.0
    )


# --------------------------------------------------
# CÁLCULO DE RENTABILIDAD
# --------------------------------------------------

st.header("Resultado del análisis")

try:
    data = SaleInputs(
        sale_price=sale_price,
        product_cost=product_cost,
        platform_fee_pct=platform_fee_pct,
        payment_fee_pct=payment_fee_pct,
        tax_pct=tax_pct,
        shipping_cost=shipping_cost,
        packaging_cost=packaging_cost,
        other_costs=other_costs
    )

    result = analyze_sale(
        data,
        target_margin_pct=target_margin_pct
    )

    # Indicadores principales

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Ganancia neta",
        f"$ {result['net_profit']:,.2f}"
    )

    col2.metric(
        "Margen real",
        f"{result['margin_pct']:.2f}%"
    )

    col3.metric(
        "Costos totales",
        f"$ {result['total_costs']:,.2f}"
    )

    st.divider()

    # Diagnóstico

    st.subheader("Diagnóstico")

    if result["net_profit"] < 0:
        st.error(
            "Esta venta genera pérdidas. "
            "Necesitás revisar el precio o reducir los costos."
        )

    elif result["margin_pct"] < target_margin_pct:
        st.warning(
            "La venta es rentable, pero no alcanza "
            "el margen objetivo que estableciste."
        )

    else:
        st.success(
            "La venta alcanza o supera tu margen objetivo."
        )

    # Precios recomendados

    st.subheader("Análisis de precios")

    col4, col5 = st.columns(2)

    col4.metric(
        "Precio de equilibrio",
        f"$ {result['break_even_price']:,.2f}"
    )

    if result["suggested_price"] is not None:
        col5.metric(
            "Precio sugerido",
            f"$ {result['suggested_price']:,.2f}"
        )
    else:
        col5.metric(
            "Precio sugerido",
            "No disponible"
        )

    st.caption(
        "El precio de equilibrio cubre los costos. "
        "El precio sugerido busca alcanzar el margen objetivo."
    )

    st.divider()

    # Desglose de costos

    st.subheader("Desglose de la operación")

    detail = pd.DataFrame({
        "Concepto": [
            "Precio de venta",
            "Costo del producto",
            "Comisión de plataforma",
            "Cargo por pago",
            "Impuestos",
            "Envío",
            "Embalaje",
            "Otros costos",
            "Costos totales",
            "Ganancia neta"
        ],
        "Importe": [
            result["sale_price"],
            result["product_cost"],
            result["platform_fee"],
            result["payment_fee"],
            result["taxes"],
            result["shipping_cost"],
            result["packaging_cost"],
            result["other_costs"],
            result["total_costs"],
            result["net_profit"]
        ]
    })

    detail["Importe"] = detail["Importe"].map(
        lambda value: f"$ {value:,.2f}"
    )

    st.dataframe(
        detail,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Los resultados dependen de los datos ingresados. "
        "Los cargos e impuestos deben verificarse con los valores reales."
    )

except (ValueError, ZeroDivisionError) as error:
    st.error(f"No se pudo realizar el cálculo: {error}")
