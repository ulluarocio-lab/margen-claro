
"""Motor de rentabilidad de Margen Claro."""

from dataclasses import dataclass, asdict


@dataclass
class SaleInputs:
    sale_price: float
    product_cost: float
    platform_fee_pct: float = 0.0
    payment_fee_pct: float = 0.0
    tax_pct: float = 0.0
    shipping_cost: float = 0.0
    packaging_cost: float = 0.0
    other_costs: float = 0.0


def analyze_sale(data: SaleInputs, target_margin_pct: float = 20.0) -> dict:

    values = asdict(data)

    if any(value < 0 for value in values.values()):
        raise ValueError("Los importes y porcentajes no pueden ser negativos.")

    if data.sale_price <= 0:
        raise ValueError("El precio de venta debe ser mayor que cero.")

    if not 0 <= target_margin_pct < 100:
        raise ValueError("El margen objetivo debe estar entre 0 y 99,99%.")

    variable_rate = (
        data.platform_fee_pct
        + data.payment_fee_pct
        + data.tax_pct
    ) / 100

    if variable_rate >= 1:
        raise ValueError("Los cargos porcentuales deben ser menores al 100%.")

    fixed_costs = (
        data.product_cost
        + data.shipping_cost
        + data.packaging_cost
        + data.other_costs
    )

    platform_fee = data.sale_price * data.platform_fee_pct / 100
    payment_fee = data.sale_price * data.payment_fee_pct / 100
    taxes = data.sale_price * data.tax_pct / 100

    total_costs = (
        fixed_costs + platform_fee + payment_fee + taxes
    )

    net_profit = data.sale_price - total_costs
    margin_pct = net_profit / data.sale_price * 100

    break_even_price = fixed_costs / (1 - variable_rate)

    denominator = 1 - variable_rate - target_margin_pct / 100

    suggested_price = (
        fixed_costs / denominator if denominator > 0 else None
    )

    return {
        "sale_price": data.sale_price,
        "product_cost": data.product_cost,
        "platform_fee": platform_fee,
        "payment_fee": payment_fee,
        "taxes": taxes,
        "shipping_cost": data.shipping_cost,
        "packaging_cost": data.packaging_cost,
        "other_costs": data.other_costs,
        "total_costs": total_costs,
        "net_profit": net_profit,
        "margin_pct": margin_pct,
        "break_even_price": break_even_price,
        "target_margin_pct": target_margin_pct,
        "suggested_price": suggested_price,
    }
