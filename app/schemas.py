from decimal import Decimal

from pydantic import BaseModel


class CartItemIn(BaseModel):
    product_id: int
    qty: int


class CartCalculateIn(BaseModel):
    items: list[CartItemIn]
    promo_code: str | None = None


class CartLine(BaseModel):
    product_id: int
    sku: str
    qty: int
    unit_price: Decimal
    line_total: Decimal


class CartCalculateOut(BaseModel):
    lines: list[CartLine]
    subtotal: Decimal
    discount: Decimal
    total: Decimal


class AvailabilityCheckIn(BaseModel):
    skus: list[str]


class AvailabilityResult(BaseModel):
    sku: str
    available: bool
    quantity: int


class AvailabilityCheckOut(BaseModel):
    items: list[AvailabilityResult]


class ProductOut(BaseModel):
    id: int
    sku: str
    name: str
    price: Decimal
    stock: int
    category_name: str
    tags: list[str]
