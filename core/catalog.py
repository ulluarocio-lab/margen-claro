
"""Análisis masivo de catálogo para Margen Claro."""

import pandas as pd


def analyze_catalog(
    df,
    product_col,
    price_col,
    cost_col,
    commission_pct=15.0,
    tax_pct=0.0,
    shipping_cost=0.0,
    other_costs=0.0,
    ad_spend_pct=0.0,
    target_margin_pct=20.0,
):
    """Calcula la rentabilidad estimada por producto."""

    if df.empty:
        raise ValueError("El archivo no contiene productos.")

    percentages = [
        commission_pct,
        tax_pct,
        ad_spend_pct,
        target_margin_pct,
    ]

    if any(float(value) < 0 for value in percentages):
        raise ValueError("Los porcentajes no pueden ser negativos.")

    if commission_pct + tax_pct + ad_spend_pct >= 100:
        raise ValueError("Los cargos porcentuales deben sumar menos del 100%.")

    if target_margin_pct >= 100:
        raise ValueError("El margen objetivo debe ser menor al 100%.")

    if shipping_cost < 0 or other_costs < 0:
        raise ValueError("Los costos adicionales no pueden ser negativos.")

    required = [product_col, price_col, cost_col]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Faltan columnas: {', '.join(missing)}")

    result = df.copy()

    result[price_col] = pd.to_numeric(result[price_col], errors="coerce")
    result[cost_col] = pd.to_numeric(result[cost_col], errors="coerce")

    result = result.dropna(subset=[product_col, price_col, cost_col])

    if result.empty:
        raise ValueError("No hay productos con precio y costo válidos.")

    if (result[price_col] <= 0).any():
        raise ValueError("Hay productos con precio igual o menor a cero.")

    if (result[cost_col] < 0).any():
        raise ValueError("Hay costos de producto negativos.")

    result["Comisión estimada"] = (
        result[price_col] * commission_pct / 100
    )
    result["Impuestos estimados"] = (
        result[price_col] * tax_pct / 100
    )
    result["Publicidad estimada"] = (
        result[price_col] * ad_spend_pct / 100
    )
    result["Envío"] = float(shipping_cost)
    result["Otros costos"] = float(other_costs)

    result["Costos totales"] = (
        result[cost_col]
        + result["Comisión estimada"]
        + result["Impuestos estimados"]
        + result["Publicidad estimada"]
        + result["Envío"]
        + result["Otros costos"]
    )

    result["Ganancia neta"] = (
        result[price_col] - result["Costos totales"]
    )

    result["Margen (%)"] = (
        result["Ganancia neta"] / result[price_col] * 100
    )

    variable_rate = (
        commission_pct + tax_pct + ad_spend_pct
    ) / 100

    fixed_costs = (
        result[cost_col]
        + float(shipping_cost)
        + float(other_costs)
    )

    denominator = 1 - variable_rate - target_margin_pct / 100

    if denominator > 0:
        result["Precio sugerido"] = fixed_costs / denominator
    else:
        result["Precio sugerido"] = None

    result["Diagnóstico"] = "RENTABLE"

    result.loc[
        result["Margen (%)"] < target_margin_pct,
        "Diagnóstico"
    ] = "REVISAR"

    result.loc[
        result["Ganancia neta"] < 0,
        "Diagnóstico"
    ] = "PÉRDIDA"

    return result


def catalog_summary(result):
    """Indicadores generales del catálogo analizado."""

    return {
        "productos": len(result),
        "ganancia_total": result["Ganancia neta"].sum(),
        "margen_promedio": result["Margen (%)"].mean(),
        "rentables": int(
            (result["Diagnóstico"] == "RENTABLE").sum()
        ),
        "revisar": int(
            (result["Diagnóstico"] == "REVISAR").sum()
        ),
        "perdida": int(
            (result["Diagnóstico"] == "PÉRDIDA").sum()
        ),
    }
