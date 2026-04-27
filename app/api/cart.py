from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Product, PromoCode
from app.db.session import get_session
from app.schemas import CartCalculateIn, CartCalculateOut, CartLine
from app.services.pricing import PricedItem, calculate_cart, line_total

router = APIRouter(prefix="/cart", tags=["cart"])


@router.post("/calculate", response_model=CartCalculateOut)
async def calculate(
    payload: CartCalculateIn,
    session: AsyncSession = Depends(get_session),
) -> CartCalculateOut:
    if not payload.items:
        raise HTTPException(400, "cart is empty")

    product_ids = [it.product_id for it in payload.items]
    rows = (
        await session.execute(select(Product).where(Product.id.in_(product_ids)))
    ).scalars().all()
    products = {p.id: p for p in rows}

    priced: list[PricedItem] = []
    lines: list[CartLine] = []
    for it in payload.items:
        p = products.get(it.product_id)
        if p is None:
            raise HTTPException(404, f"product {it.product_id} not found")
        priced_item = PricedItem(
            product_id=p.id, sku=p.sku, qty=it.qty, unit_price=p.base_price
        )
        priced.append(priced_item)
        lines.append(
            CartLine(
                product_id=p.id,
                sku=p.sku,
                qty=it.qty,
                unit_price=p.base_price,
                line_total=line_total(priced_item),
            )
        )

    promo_pct = 0
    if payload.promo_code:
        promo = (
            await session.execute(
                select(PromoCode).where(PromoCode.code == payload.promo_code)
            )
        ).scalar_one_or_none()
        if promo is None:
            raise HTTPException(404, "promo code not found")
        promo_pct = promo.discount_pct

    subtotal, discount, total = calculate_cart(priced, promo_pct=promo_pct)

    return CartCalculateOut(
        lines=lines,
        subtotal=subtotal,
        discount=discount,
        total=total,
    )
