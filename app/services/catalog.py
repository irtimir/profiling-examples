from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.db.models import Category, Product
from app.schemas import ProductOut


_SORTS = {
    "price": Product.base_price.asc(),
    "-price": Product.base_price.desc(),
    "name": Product.name.asc(),
    "-name": Product.name.desc(),
}


async def list_products(
    session: AsyncSession,
    *,
    category: str | None,
    min_price: float | None,
    sort: str,
    limit: int,
    offset: int,
) -> list[ProductOut]:
    stmt = (
        select(Product)
        .options(joinedload(Product.category), selectinload(Product.tags))
        .order_by(_SORTS.get(sort, Product.base_price.asc()))
        .offset(offset)
        .limit(limit)
    )
    if category:
        stmt = stmt.join(Category).where(Category.slug == category)
    if min_price is not None:
        stmt = stmt.where(Product.base_price >= min_price)

    rows = (await session.execute(stmt)).scalars().unique().all()
    return [
        ProductOut(
            id=p.id,
            sku=p.sku,
            name=p.name,
            price=p.base_price,
            stock=p.stock,
            category_name=p.category.name,
            tags=[t.name for t in p.tags],
        )
        for p in rows
    ]
