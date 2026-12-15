
import io

import pandas as pd
import streamlit as st

from core.profitability import SaleInputs, analyze_sale
from core.catalog import analyze_catalog, catalog_summary


# ==================================================
# CONFIGURACIÓN GENERAL
# ==================================================

st.set_page_config(
    page_title="Margen Claro",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Margen Claro")
st.caption("Tu asesor comercial para vender con rentabilidad.")

st.markdown(
    """
    Analizá tus ventas, entendé tus costos y tomá mejores
    decisiones comerciales. Detectá qué productos conviene
    impulsar, cuáles necesitan ajustes y dónde estás perdiendo margen.
    """
)


# ==================================================
# PESTAÑAS PRINCIPALES
# ==================================================

tab_individual, tab_catalogo = st.tabs([
    "🧮 Rentabilidad por venta",
    "📦 Asesor comercial de catálogo"
])


# ==================================================
# 1. CALCULADORA INDIVIDUAL
# ==================================================

with tab_individual:

    st.header("Análisis de una venta")
    st.write(
        "Calculá cuánto ganás realmente por cada operación "
        "y qué precio necesitás para alcanzar tu objetivo."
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

    st.subheader("Resultado del análisis")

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
        st.subheader("Diagnóstico comercial")

        if result["net_profit"] < 0:
            st.error(
                "Esta venta genera pérdidas. "
                "Revisá el precio o buscá reducir los costos."
            )

        elif result["margin_pct"] < target_margin_pct:
            st.warning(
                "La venta es rentable, pero no alcanza "
                "el margen objetivo establecido."
            )

        else:
            st.success(
                "La venta alcanza o supera tu margen objetivo."
            )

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

    except (ValueError, ZeroDivisionError) as error:
        st.error(f"No se pudo realizar el cálculo: {error}")


# ==================================================
# 2. ASESOR COMERCIAL DE CATÁLOGO
# ==================================================

with tab_catalogo:

    st.header("Asesor comercial")
    st.write(
        "Analizá todos tus productos en conjunto. "
        "Detectá oportunidades, márgenes bajos y productos "
        "que pueden estar generando pérdidas."
    )

    st.info(
        "Podés cargar un archivo Excel o CSV. "
        "El análisis utiliza los costos y porcentajes que configures."
    )

    uploaded_file = st.file_uploader(
        "Cargá tu catálogo de productos",
        type=["xlsx", "csv"],
        key="catalog_upload"
    )

    if uploaded_file is not None:

        try:

            if uploaded_file.name.lower().endswith(".csv"):
                catalog_df = pd.read_csv(uploaded_file)
            else:
                catalog_df = pd.read_excel(uploaded_file)

            if catalog_df.empty:
                st.warning("El archivo no contiene productos.")

            else:

                st.success(
                    f"Archivo cargado correctamente: "
                    f"{len(catalog_df)} filas."
                )

                columns = catalog_df.columns.tolist()

                st.subheader("1. Identificar columnas")

                col1, col2, col3 = st.columns(3)

                product_col = col1.selectbox(
                    "Nombre del producto",
                    columns,
                    key="product_column"
                )

                price_col = col2.selectbox(
                    "Precio de venta",
                    columns,
                    index=min(1, len(columns) - 1),
                    key="price_column"
                )

                cost_col = col3.selectbox(
                    "Costo del producto",
                    columns,
                    index=min(2, len(columns) - 1),
                    key="cost_column"
                )

                st.subheader("2. Configurar costos comerciales")

                st.caption(
                    "Estos valores son configurables. "
                    "No representan tarifas universales de Mercado Libre."
                )

                c1, c2, c3 = st.columns(3)

                commission_pct = c1.number_input(
                    "Comisión estimada (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=15.0,
                    step=0.5,
                    key="catalog_commission"
                )

                tax_pct = c2.number_input(
                    "Impuestos estimados (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=0.0,
                    step=0.5,
                    key="catalog_tax"
                )

                ad_spend_pct = c3.number_input(
                    "Publicidad sobre ventas (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=0.0,
                    step=0.5,
                    key="catalog_ads"
                )

                c4, c5, c6 = st.columns(3)

                shipping_cost = c4.number_input(
                    "Envío por unidad ($)",
                    min_value=0.0,
                    value=0.0,
                    step=100.0,
                    key="catalog_shipping"
                )

                other_costs = c5.number_input(
                    "Otros costos por unidad ($)",
                    min_value=0.0,
                    value=0.0,
                    step=100.0,
                    key="catalog_other"
                )

                target_margin_pct = c6.number_input(
                    "Margen objetivo (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=20.0,
                    step=1.0,
                    key="catalog_margin"
                )

                st.caption(
                    "La publicidad se estima como porcentaje del precio "
                    "de venta. Todavía no estamos leyendo campañas ni "
                    "resultados reales de Mercado Ads."
                )

                analyze_button = st.button(
                    "Analizar mi catálogo",
                    type="primary",
                    use_container_width=True
                )

                if analyze_button:

                    try:

                        result = analyze_catalog(
                            catalog_df,
                            product_col=product_col,
                            price_col=price_col,
                            cost_col=cost_col,
                            commission_pct=commission_pct,
                            tax_pct=tax_pct,
                            shipping_cost=shipping_cost,
                            other_costs=other_costs,
                            ad_spend_pct=ad_spend_pct,
                            target_margin_pct=target_margin_pct
                        )

                        st.session_state["catalog_result"] = result
                        st.session_state["catalog_filename"] = uploaded_file.name

                    except ValueError as error:
                        st.error(str(error))

                # ------------------------------------------
                # RESULTADOS
                # ------------------------------------------

                if "catalog_result" in st.session_state:

                    result = st.session_state["catalog_result"]
                    summary = catalog_summary(result)

                    st.divider()
                    st.header("3. Diagnóstico de tu catálogo")

                    a, b, c, d = st.columns(4)

                    a.metric(
                        "Productos analizados",
                        summary["productos"]
                    )

                    b.metric(
                        "Rentables",
                        summary["rentables"]
                    )

                    c.metric(
                        "Necesitan revisión",
                        summary["revisar"]
                    )

                    d.metric(
                        "Con pérdidas",
                        summary["perdida"]
                    )

                    st.subheader("Rentabilidad estimada")

                    x, y = st.columns(2)

                    x.metric(
                        "Suma de ganancias por unidad",
                        f"$ {summary['ganancia_total']:,.2f}"
                    )

                    y.metric(
                        "Margen promedio",
                        f"{summary['margen_promedio']:.2f}%"
                    )

                    st.caption(
                        "La suma de ganancias corresponde a una unidad "
                        "de cada producto analizado, no a las ventas "
                        "totales del negocio."
                    )

                    # --------------------------------------
                    # DISTRIBUCIÓN DE DIAGNÓSTICOS
                    # --------------------------------------

                    st.subheader("Estado de los productos")

                    diagnosis_data = pd.DataFrame({
                        "Estado": [
                            "Rentables",
                            "Revisar",
                            "Pérdida"
                        ],
                        "Cantidad": [
                            summary["rentables"],
                            summary["revisar"],
                            summary["perdida"]
                        ]
                    })

                    st.bar_chart(
                        diagnosis_data.set_index("Estado")
                    )

                    # --------------------------------------
                    # RECOMENDACIONES COMERCIALES
                    # --------------------------------------

                    st.divider()
                    st.subheader("4. Recomendaciones del asesor")

                    if summary["perdida"] > 0:

                        st.error(
                            f"Hay {summary['perdida']} productos "
                            "que generan pérdidas con los valores "
                            "configurados. Revisá sus precios y costos "
                            "antes de seguir impulsándolos."
                        )

                    if summary["revisar"] > 0:

                        st.warning(
                            f"Hay {summary['revisar']} productos que "
                            "no alcanzan tu margen objetivo. "
                            "Evaluá ajustar precios o reducir costos."
                        )

                    if summary["rentables"] > 0:

                        st.success(
                            f"Tenés {summary['rentables']} productos "
                            "que alcanzan el margen objetivo. "
                            "Podés considerarlos para priorizar "
                            "tu estrategia comercial."
                        )

                    if ad_spend_pct > 0:

                        st.info(
                            f"Estás contemplando un {ad_spend_pct:.2f}% "
                            "de publicidad sobre cada venta. "
                            "Compará este costo estimado con el gasto "
                            "real de tus campañas para medir su impacto."
                        )

                    # --------------------------------------
                    # TABLA DE RESULTADOS
                    # --------------------------------------

                    st.divider()
                    st.subheader("5. Resultado por producto")

                    st.dataframe(
                        result,
                        use_container_width=True,
                        hide_index=True
                    )

                    # --------------------------------------
                    # DESCARGA DEL INFORME
                    # --------------------------------------

                    st.subheader("6. Descargar informe")

                    excel_buffer = io.BytesIO()

                    with pd.ExcelWriter(
                        excel_buffer,
                        engine="openpyxl"
                    ) as writer:

                        result.to_excel(
                            writer,
                            index=False,
                            sheet_name="Análisis de catálogo"
                        )

                        diagnosis_data.to_excel(
                            writer,
                            index=False,
                            sheet_name="Resumen"
                        )

                    st.download_button(
                        label="📥 Descargar informe Excel",
                        data=excel_buffer.getvalue(),
                        file_name="margen_claro_analisis.xlsx",
                        mime=(
                            "application/vnd.openxmlformats-officedocument."
                            "spreadsheetml.sheet"
                        ),
                        use_container_width=True
                    )

        except Exception as error:
            st.error(
                f"No se pudo procesar el archivo: {error}"
            )


# ==================================================
# PIE DE PÁGINA
# ==================================================

st.divider()

st.caption(
    "Margen Claro | Asesor comercial para vendedores online. "
    "Los resultados son estimaciones basadas en los datos ingresados."
)
