
import streamlit as st
import pandas as pd

from core.profitability import SaleInputs, analyze_sale


st.set_page_config(
    page_title="Margen Claro",
    page_icon="📊",
    layout="wide"
)

st.title("Margen Claro")
st.caption("Analizá tus ventas. Conocé tu rentabilidad real.")

st.markdown(
    "Calculá cuánto ganás realmente por cada venta y "
    "descubrí qué precio necesitás para alcanzar tu margen objetivo."
)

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

    st.subheader("Costos porcentuales")

    platform_fee_pct = st.number_input(
        "Comisión de la plataforma (%)",
        min_value=0.0,
        max_value=100.0,
        value=15.0,
        step=0.5
    )

    payment_fee_pct = st.number_input(
        "Costo de cobro (%)",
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

    st.subheader("Otros costos")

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
        "Otros gastos ($)",
        min_value=0.0,
        value=0.0,
        step=100.0
    )

    target_margin_pct = st.number_input(
        "Margen objetivo (%)",
        min_value=0.0,
        max_value=99.0,
        value=20.0,
        step=1.0
    )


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

    st.divider()
    st.subheader("Resultado del análisis")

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

    if result["net_profit"] < 0:
        st.error("Esta venta genera una pérdida.")
    elif result["margin_pct"] < target_margin_pct:
        st.warning("La venta es rentable, pero no alcanza tu margen objetivo.")
    else:
        st.success("La venta alcanza tu margen objetivo.")

    st.subheader("Análisis de costos")

    detail = pd.DataFrame({
        "Concepto": [
            "Costo del producto",
            "Comisión de plataforma",
            "Costo de cobro",
            "Impuestos",
            "Envío",
            "Embalaje",
            "Otros gastos"
        ],
        "Importe": [
            result["product_cost"],
            result["platform_fee"],
            result["payment_fee"],
            result["taxes"],
            result["shipping_cost"],
            result["packaging_cost"],
            result["other_costs"]
        ]
    })

    st.dataframe(
        detail,
        hide_index=True,
        use_container_width=True
    )

    st.divider()
    st.subheader("Estrategia de precios")

    col1, col2 = st.columns(2)

    col1.metric(
        "Precio de equilibrio",
        f"$ {result['break_even_price']:,.2f}"
    )

    if result["suggested_price"] is not None:
        col2.metric(
            "Precio sugerido",
            f"$ {result['suggested_price']:,.2f}"
        )
    else:
        col2.metric("Precio sugerido", "No disponible")

    st.caption(
        "Los resultados son estimaciones según los datos ingresados. "
        "La integración con Mercado Libre se incorporará más adelante."
    )

except ValueError as error:
    st.error(str(error))
