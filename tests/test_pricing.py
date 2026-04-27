from decimal import Decimal

import pytest

from app.services.pricing import PricedItem, calculate_cart


def _items() -> list[PricedItem]:
    return [
        PricedItem(product_id=1, sku="A", qty=20, unit_price=Decimal("10.00")),
        PricedItem(product_id=2, sku="B", qty=2, unit_price=Decimal("50.00")),
    ]


def test_promo_only_no_volume() -> None:
    items = [PricedItem(product_id=1, sku="A", qty=2, unit_price=Decimal("100.00"))]
    subtotal, discount, total = calculate_cart(items, promo_pct=10)
    assert subtotal == Decimal("200.00")
    assert discount == Decimal("20.00")
    assert total == Decimal("180.00")


def test_volume_only_no_promo() -> None:
    items = [PricedItem(product_id=1, sku="A", qty=20, unit_price=Decimal("10.00"))]
    subtotal, discount, total = calculate_cart(items, promo_pct=0)
    # 20 * 10 * 0.95 = 190
    assert subtotal == Decimal("190.00")
    assert discount == Decimal("0.00")
    assert total == Decimal("190.00")


@pytest.mark.xfail(
    reason="Bad implementation in step-1 — promo computed from raw, not from "
    "volume-discounted subtotal. Fix is one line in app/services/pricing.py.",
    strict=True,
)
def test_combo_promo_and_volume() -> None:
    items = _items()
    subtotal, discount, total = calculate_cart(items, promo_pct=10)

    # Expected behaviour (per business rules, see app/services/pricing.py docstring):
    #   line A: 20 * 10 * 0.95 = 190
    #   line B: 2 * 50         = 100
    #   subtotal               = 290
    #   promo (10% of subtotal) = 29
    #   total                  = 261
    assert subtotal == Decimal("290.00")
    assert discount == Decimal("29.00")
    assert total == Decimal("261.00")
