
import streamlit as st
import pandas as pd
from io import BytesIO

from core.profitability import SaleInputs, analyze_sale
from core.catalog import analyze_catalog, catalog_summary


# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Margen Claro",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Margen Claro")
st.caption("Analizá tus ventas. Conocé tu rentabilidad real.")

st.markdown(
    """
    Tu herramienta para conocer la rentabilidad de cada venta
    y analizar todo tu catálogo de productos.
    """
)


# --------------------------------------------------
# FUNCIONES AUXILIARES
# --------------------------------------------------

def format_money(value):
    return f"$ {value:,.2f}"


def read_catalog(uploaded_file):
    """Lee archivos Excel o CSV."""

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        try:
            return pd.read_csv(
                uploaded_file,
                sep=None,
                engine="python"
            )
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            return pd.read_csv(
                uploaded_file,
                sep=None,
                engine="python",
                encoding="latin-1"
            )

    return pd.read_excel(uploaded_file)


def excel_report(dataframe):
    """Genera un Excel descargable."""

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(
            writer,
            index=False,
            sheet_name="Rentabilidad"
        )

    output.seek(0)
    return output.getvalue()


# --------------------------------------------------
# NAVEGACIÓN
# --------------------------------------------------

tab_sale, tab_catalog = st.tabs([
    "🧮 Venta individual",
    "📦 Análisis de catálogo"
])


# ==================================================
# MÓDULO 1: VENTA INDIVIDUAL
# ==================================================

with tab_sale:

    st.header("Calculadora de rentabilidad")
    st.write(
        "Calculá cuánto ganás realmente por cada operación."
    )

    with st.sidebar:
        st.header("Datos de la venta")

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
            format_money(result["net_profit"])
        )

        col2.metric(
            "Margen real",
            f'{result["margin_pct"]:.2f}%'
        )

        col3.metric(
            "Costos totales",
            format_money(result["total_costs"])
        )

        st.divider()
        st.subheader("Diagnóstico")

        if result["net_profit"] < 0:
            st.error(
                "Esta venta genera pérdidas. "
                "Revisá el precio o reducí los costos."
            )

        elif result["margin_pct"] < target_margin_pct:
            st.warning(
                "La venta es rentable, pero no alcanza "
                "el margen objetivo."
            )

        else:
            st.success(
                "La venta alcanza o supera tu margen objetivo."
            )

        st.subheader("Análisis de precios")

        col4, col5 = st.columns(2)

        col4.metric(
            "Precio de equilibrio",
            format_money(result["break_even_price"])
        )

        if result["suggested_price"] is not None:
            col5.metric(
                "Precio sugerido",
                format_money(result["suggested_price"])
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

        detail["Importe"] = detail["Importe"].map(format_money)

        st.dataframe(
            detail,
            hide_index=True,
            use_container_width=True
        )

    except (ValueError, ZeroDivisionError) as error:
        st.error(f"No se pudo realizar el cálculo: {error}")

    st.caption(
        "Los resultados son estimaciones según los datos ingresados. "
        "Verificá los cargos e impuestos aplicables a cada operación."
    )


# ==================================================
# MÓDULO 2: ANÁLISIS MASIVO DE CATÁLOGO
# ==================================================

with tab_catalog:

    st.header("Análisis masivo de catálogo")

    st.write(
        """
        Subí tu listado de productos y obtené un diagnóstico
        de rentabilidad de todo tu catálogo en una sola operación.
        """
    )

    uploaded_file = st.file_uploader(
        "Cargá tu catálogo de productos",
        type=["xlsx", "xls", "csv"],
        help="El archivo debe incluir producto, precio de venta y costo."
    )

    if uploaded_file is not None:

        try:
            df = read_catalog(uploaded_file)

            if df.empty:
                st.error("El archivo no contiene productos.")

            else:
                st.success(
                    f"Archivo cargado correctamente: {len(df)} filas."
                )

                st.subheader("Vista previa del archivo")

                st.dataframe(
                    df.head(10),
                    hide_index=True,
                    use_container_width=True
                )

                columns = list(df.columns)

                st.divider()
                st.subheader("Configuración de columnas")

                col1, col2, col3 = st.columns(3)

                with col1:
                    product_col = st.selectbox(
                        "Columna de producto",
                        columns,
                        index=0
                    )

                with col2:
                    price_col = st.selectbox(
                        "Columna de precio de venta",
                        columns,
                        index=min(1, len(columns) - 1)
                    )

                with col3:
                    cost_col = st.selectbox(
                        "Columna de costo del producto",
                        columns,
                        index=min(2, len(columns) - 1)
                    )

                st.divider()
                st.subheader("Costos y parámetros")

                col4, col5, col6 = st.columns(3)

                with col4:
                    commission_pct = st.number_input(
                        "Comisión de plataforma (%)",
                        min_value=0.0,
                        max_value=99.0,
                        value=15.0,
                        step=0.5,
                        key="catalog_commission"
                    )

                    tax_pct = st.number_input(
                        "Impuestos (%)",
                        min_value=0.0,
                        max_value=99.0,
                        value=0.0,
                        step=0.5,
                        key="catalog_tax"
                    )

                with col5:
                    shipping = st.number_input(
                        "Envío por producto ($)",
                        min_value=0.0,
                        value=0.0,
                        step=100.0,
                        key="catalog_shipping"
                    )

                    other = st.number_input(
                        "Otros costos por producto ($)",
                        min_value=0.0,
                        value=0.0,
                        step=100.0,
                        key="catalog_other"
                    )

                with col6:
                    ad_spend_pct = st.number_input(
                        "Publicidad estimada (%)",
                        min_value=0.0,
                        max_value=99.0,
                        value=0.0,
                        step=0.5,
                        key="catalog_ads"
                    )

                    target_margin = st.number_input(
                        "Margen objetivo (%)",
                        min_value=0.0,
                        max_value=99.0,
                        value=20.0,
                        step=1.0,
                        key="catalog_margin"
                    )

                st.caption(
                    "La publicidad se estima como porcentaje de la venta. "
                    "No representa todavía datos reales de campañas de Mercado Ads."
                )

                st.divider()

                if st.button(
                    "Analizar catálogo",
                    type="primary",
                    use_container_width=True
                ):

                    try:
                        result_df = analyze_catalog(
                            df=df,
                            product_col=product_col,
                            price_col=price_col,
                            cost_col=cost_col,
                            commission_pct=commission_pct,
                            tax_pct=tax_pct,
                            shipping_cost=shipping,
                            other_costs=other,
                            ad_spend_pct=ad_spend_pct,
                            target_margin_pct=target_margin
                        )

                        summary = catalog_summary(result_df)

                        st.session_state["catalog_result"] = result_df
                        st.session_state["catalog_summary"] = summary

                    except (ValueError, TypeError, KeyError) as error:
                        st.error(
                            f"No se pudo analizar el catálogo: {error}"
                        )

                if "catalog_result" in st.session_state:

                    result_df = st.session_state["catalog_result"]
                    summary = st.session_state["catalog_summary"]

                    st.divider()
                    st.header("Resultados del catálogo")

                    m1, m2, m3, m4 = st.columns(4)

                    m1.metric(
                        "Productos analizados",
                        summary["productos"]
                    )

                    m2.metric(
                        "Suma de ganancias por unidad",
                        format_money(summary["ganancia_total"])
                    )

                    m3.metric(
                        "Margen promedio",
                        f'{summary["margen_promedio"]:.2f}%'
                    )

                    m4.metric(
                        "Productos con pérdidas",
                        summary["perdida"]
                    )

                    st.caption(
                        "La suma de ganancias supone una unidad de cada producto; "
                        "no representa ventas reales ni cantidades vendidas."
                    )

                    st.subheader("Diagnóstico de productos")

                    d1, d2, d3 = st.columns(3)

                    d1.metric("Rentables", summary["rentables"])
                    d2.metric("Para revisar", summary["revisar"])
                    d3.metric("Con pérdidas", summary["perdida"])

                    st.divider()
                    st.subheader("Detalle por producto")

                    st.dataframe(
                        result_df,
                        hide_index=True,
                        use_container_width=True,
                        column_config={
                            "Margen (%)": st.column_config.NumberColumn(
                                format="%.2f%%"
                            ),
                            "Ganancia neta": st.column_config.NumberColumn(
                                format="$ %.2f"
                            ),
                            "Precio sugerido": st.column_config.NumberColumn(
                                format="$ %.2f"
                            )
                        }
                    )

                    st.divider()
                    st.subheader("Descargar informe")

                    report = excel_report(result_df)

                    st.download_button(
                        label="📥 Descargar informe Excel",
                        data=report,
                        file_name="margen_claro_analisis.xlsx",
                        mime=(
                            "application/vnd.openxmlformats-officedocument."
                            "spreadsheetml.sheet"
                        ),
                        use_container_width=True
                    )

        except Exception as error:
            st.error(
                f"No se pudo leer el archivo. Verificá el formato: {error}"
            )


# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.caption(
    "Margen Claro | Herramienta de análisis de rentabilidad "
    "para vendedores online."
)

