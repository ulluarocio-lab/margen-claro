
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
    """
    Lee tres formatos:
    1. Excel cruzado con costos: Catalogo completo.
    2. Excel preparado: Listos para analizar.
    3. Exportación original de Mercado Libre.
    """

    file_bytes = uploaded_file.getvalue()
    book = pd.ExcelFile(BytesIO(file_bytes))

    # ----------------------------------------------
    # FORMATO 1: CATÁLOGO CRUZADO CON COSTOS
    # ----------------------------------------------

    if "Catalogo completo" in book.sheet_names:

        raw = pd.read_excel(
            BytesIO(file_bytes),
            sheet_name="Catalogo completo"
        )

        required = [
            "SKU",
            "Producto",
            "Precio",
            "Stock",
            "Costo"
        ]

        missing = [
            column for column in required
            if column not in raw.columns
        ]

        if missing:
            raise ValueError(
                "Faltan columnas en el catálogo cruzado: "
                + ", ".join(missing)
            )

        data = raw[required].copy()

    # ----------------------------------------------
    # FORMATO 2: LISTOS PARA ANALIZAR
    # ----------------------------------------------

    elif "Listos para analizar" in book.sheet_names:

        raw = pd.read_excel(
            BytesIO(file_bytes),
            sheet_name="Listos para analizar"
        )

        required = [
            "SKU",
            "Producto",
            "Precio",
            "Stock",
            "Costo"
        ]

        missing = [
            column for column in required
            if column not in raw.columns
        ]

        if missing:
            raise ValueError(
                "Faltan columnas en la hoja preparada: "
                + ", ".join(missing)
            )

        data = raw[required].copy()

    # ----------------------------------------------
    # FORMATO 3: EXPORTACIÓN ORIGINAL DE MERCADO LIBRE
    # ----------------------------------------------

    elif "Publicaciones" in book.sheet_names:

        raw = pd.read_excel(
            BytesIO(file_bytes),
            sheet_name="Publicaciones",
            header=3
        )

        required = [
            "SKU",
            "Título",
            "Precio",
            "Stock en tu depósito"
        ]

        missing = [
            column for column in required
            if column not in raw.columns
        ]

        if missing:
            raise ValueError(
                "La hoja Publicaciones no tiene las columnas esperadas: "
                + ", ".join(missing)
            )

        data = raw[
            [
                "SKU",
                "Título",
                "Precio",
                "Stock en tu depósito"
            ]
        ].copy()

        data = data.rename(
            columns={
                "Título": "Producto",
                "Stock en tu depósito": "Stock"
            }
        )

        # Si el archivo original ya tiene una columna Costo,
        # la conserva. Si no, deja los costos vacíos.
        if "Costo" in raw.columns:
            data["Costo"] = raw["Costo"]
        else:
            data["Costo"] = float("nan")

    else:

        raise ValueError(
            "No reconozco el formato del archivo. "
            "Subí el Excel de Mercado Libre o el catálogo "
            "cruzado con costos."
        )

    # ----------------------------------------------
    # NORMALIZACIÓN DE DATOS
    # ----------------------------------------------

    data["SKU"] = (
        data["SKU"]
        .astype(str)
        .str.strip()
    )

    data["Producto"] = (
        data["Producto"]
        .astype(str)
        .str.strip()
    )

    data["Precio"] = pd.to_numeric(
        data["Precio"],
        errors="coerce"
    )

    data["Stock"] = pd.to_numeric(
        data["Stock"],
        errors="coerce"
    ).fillna(0)

    data["Costo"] = pd.to_numeric(
        data["Costo"],
        errors="coerce"
    )

    data = data[
        ~data["SKU"].isin(["", "SKU", "nan", "None"])
    ]

    data = data.dropna(
        subset=["Precio"]
    )

    data = data[
        data["Producto"].notna()
        & (data["Producto"] != "")
    ]

    if data.empty:
        raise ValueError(
            "No encontré publicaciones con SKU y precio válidos."
        )

    return data[
        ["SKU", "Producto", "Precio", "Stock", "Costo"]
    ].reset_index(drop=True)


def excel_report(dataframe):
    """Genera un Excel descargable."""

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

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

        detail["Importe"] = detail["Importe"].map(
            format_money
        )

        st.dataframe(
            detail,
            hide_index=True,
            use_container_width=True
        )

    except (ValueError, ZeroDivisionError) as error:

        st.error(
            f"No se pudo realizar el cálculo: {error}"
        )

    st.caption(
        "Los resultados son estimaciones según los datos ingresados. "
        "Verificá los cargos e impuestos aplicables a cada operación."
    )


# ==================================================
# MÓDULO 2: ANÁLISIS MASIVO DE CATÁLOGO
# ==================================================

with tab_catalog:

    st.header("Análisis de catálogo de Mercado Libre")

    st.write(
        "Subí tu catálogo con los costos cruzados. "
        "Margen Claro reconocerá los productos y conservará "
        "los costos que ya fueron identificados."
    )

    uploaded_file = st.file_uploader(
        "Cargá tu archivo Excel",
        type=["xlsx"],
        help=(
            "Podés subir el catálogo cruzado con costos "
            "o la exportación original de Mercado Libre."
        ),
        key="catalog_file_uploader"
    )

    if uploaded_file is not None:

        try:

            catalog_df = read_catalog(uploaded_file)

            st.success(
                f"Se reconocieron {len(catalog_df)} publicaciones."
            )

            matched_costs = catalog_df["Costo"].notna().sum()
            missing_costs = catalog_df["Costo"].isna().sum()

            col_a, col_b = st.columns(2)

            col_a.metric(
                "Costos identificados",
                int(matched_costs)
            )

            col_b.metric(
                "Costos pendientes",
                int(missing_costs)
            )

            if missing_costs > 0:

                st.warning(
                    f"Hay {missing_costs} publicaciones sin costo. "
                    "Completá esos valores antes de analizar."
                )

            else:

                st.success(
                    "Todos los productos tienen costo de compra."
                )

            st.info(
                "Podés editar los costos directamente en la tabla. "
                "Los SKU, productos, precios y stocks se mantienen "
                "protegidos para evitar modificaciones accidentales."
            )

            edited_df = st.data_editor(
                catalog_df,
                hide_index=True,
                use_container_width=True,
                num_rows="fixed",

                column_config={

                    "SKU": st.column_config.TextColumn(
                        "SKU",
                        disabled=True
                    ),

                    "Producto": st.column_config.TextColumn(
                        "Producto",
                        disabled=True,
                        width="large"
                    ),

                    "Precio": st.column_config.NumberColumn(
                        "Precio de venta ($)",
                        disabled=True,
                        format="$ %.2f"
                    ),

                    "Stock": st.column_config.NumberColumn(
                        "Stock",
                        disabled=True,
                        format="%.0f"
                    ),

                    "Costo": st.column_config.NumberColumn(
                        "Costo de compra ($)",
                        min_value=0.0,
                        step=100.0,
                        format="$ %.2f",
                        required=True
                    )
                },

                key="mercadolibre_catalog_editor"
            )

            # Recalcular pendientes después de editar la tabla.
            missing_costs = edited_df["Costo"].isna().sum()

            st.divider()

            st.subheader("Costos y parámetros")

            col1, col2, col3 = st.columns(3)

            with col1:

                commission_pct = st.number_input(
                    "Comisión de plataforma (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=15.0,
                    step=0.5,
                    key="ml_catalog_commission"
                )

                tax_pct = st.number_input(
                    "Impuestos (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=0.0,
                    step=0.5,
                    key="ml_catalog_tax"
                )

            with col2:

                shipping = st.number_input(
                    "Envío por producto ($)",
                    min_value=0.0,
                    value=0.0,
                    step=100.0,
                    key="ml_catalog_shipping"
                )

                other = st.number_input(
                    "Otros costos por producto ($)",
                    min_value=0.0,
                    value=0.0,
                    step=100.0,
                    key="ml_catalog_other"
                )

            with col3:

                ad_spend_pct = st.number_input(
                    "Publicidad estimada (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=0.0,
                    step=0.5,
                    key="ml_catalog_ads"
                )

                target_margin = st.number_input(
                    "Margen objetivo (%)",
                    min_value=0.0,
                    max_value=99.0,
                    value=20.0,
                    step=1.0,
                    key="ml_catalog_margin"
                )

            st.caption(
                "La publicidad se estima como porcentaje del precio. "
                "Todavía no son datos reales de campañas de Mercado Ads. "
                "Verificá la comisión real de cada publicación antes "
                "de tomar decisiones."
            )

            st.divider()

            if st.button(
                "Analizar catálogo",
                type="primary",
                use_container_width=True,
                key="analyze_ml_catalog"
            ):

                if missing_costs > 0:

                    st.error(
                        "Completá todos los costos de compra "
                        "antes de analizar."
                    )

                else:

                    try:

                        result_df = analyze_catalog(
                            df=edited_df,
                            product_col="Producto",
                            price_col="Precio",
                            cost_col="Costo",
                            commission_pct=commission_pct,
                            tax_pct=tax_pct,
                            shipping_cost=shipping,
                            other_costs=other,
                            ad_spend_pct=ad_spend_pct,
                            target_margin_pct=target_margin
                        )

                        st.session_state["catalog_result"] = result_df

                        st.session_state["catalog_summary"] = (
                            catalog_summary(result_df)
                        )

                    except (
                        ValueError,
                        TypeError,
                        KeyError
                    ) as error:

                        st.error(
                            f"No se pudo analizar el catálogo: {error}"
                        )

            # ------------------------------------------
            # RESULTADOS
            # ------------------------------------------

            if "catalog_result" in st.session_state:

                result_df = st.session_state["catalog_result"]

                summary = st.session_state["catalog_summary"]

                st.divider()

                st.header("Resultados del catálogo")

                m1, m2, m3, m4 = st.columns(4)

                m1.metric(
                    "Publicaciones analizadas",
                    summary["productos"]
                )

                m2.metric(
                    "Ganancia por una unidad de cada publicación",
                    format_money(summary["ganancia_total"])
                )

                m3.metric(
                    "Margen promedio",
                    f'{summary["margen_promedio"]:.2f}%'
                )

                m4.metric(
                    "Publicaciones con pérdidas",
                    summary["perdida"]
                )

                st.caption(
                    "La ganancia total supone una unidad de cada publicación; "
                    "no representa ventas reales ni multiplica por el stock."
                )

                d1, d2, d3 = st.columns(3)

                d1.metric(
                    "Rentables",
                    summary["rentables"]
                )

                d2.metric(
                    "Para revisar",
                    summary["revisar"]
                )

                d3.metric(
                    "Con pérdidas",
                    summary["perdida"]
                )

                st.subheader(
                    "Diagnóstico por publicación"
                )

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

                report = excel_report(result_df)

                st.download_button(
                    "📥 Descargar análisis en Excel",
                    data=report,
                    file_name=(
                        "margen_claro_analisis_mercado_libre.xlsx"
                    ),
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "spreadsheetml.sheet"
                    ),
                    use_container_width=True
                )

        except Exception as error:

            st.error(
                f"No se pudo leer el archivo: {error}"
            )


# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.caption(
    "Margen Claro | Herramienta de análisis de rentabilidad "
    "para vendedores online."
)
