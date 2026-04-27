from dataclasses import dataclass
from decimal import Decimal


@dataclass
class PricedItem:
    product_id: int
    sku: str
    qty: int
    unit_price: Decimal


def line_total(item: PricedItem) -> Decimal:
    line = item.unit_price * item.qty
    if item.qty >= 50:
        line *= Decimal("0.90")
    elif item.qty >= 10:
        line *= Decimal("0.95")
    return line.quantize(Decimal("0.01"))


def calculate_cart(items: list[PricedItem], promo_pct: int = 0) -> tuple[Decimal, Decimal, Decimal]:
    subtotal = Decimal("0")
    for item in items:
        subtotal += line_total(item)

    discount = Decimal("0")
    if promo_pct:
        raw_subtotal = sum((it.unit_price * it.qty for it in items), Decimal("0"))
        discount = (raw_subtotal * Decimal(promo_pct) / Decimal(100)).quantize(Decimal("0.01"))

    total = (subtotal - discount).quantize(Decimal("0.01"))
    return subtotal.quantize(Decimal("0.01")), discount, total
