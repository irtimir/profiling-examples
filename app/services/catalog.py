from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Category, Product, ProductTag, Tag
from app.schemas import ProductOut


async def list_products(
    session: AsyncSession,
    *,
    category: str | None,
    min_price: float | None,
    sort: str,
    limit: int,
    offset: int,
) -> list[ProductOut]:
    stmt = select(Product)
    if category:
        cat_q = select(Category.id).where(Category.slug == category)
        cat_id = (await session.execute(cat_q)).scalar_one_or_none()
        if cat_id is None:
            return []
        stmt = stmt.where(Product.category_id == cat_id)

    # Intentionally fetch a large page so the N+1 cost is visible.
    stmt = stmt.limit(500)
    rows: list[Product] = list((await session.execute(stmt)).scalars().all())

    out: list[ProductOut] = []
    for p in rows:
        cat = await session.get(Category, p.category_id)  # N+1
        tags_stmt = (
            select(Tag.name)
            .join(ProductTag, ProductTag.tag_id == Tag.id)
            .where(ProductTag.product_id == p.id)
        )
        tag_names = list((await session.execute(tags_stmt)).scalars().all())  # N+1

        out.append(
            ProductOut(
                id=p.id,
                sku=p.sku,
                name=p.name,
                price=p.base_price,
                stock=p.stock,
                category_name=cat.name if cat else "",
                tags=tag_names,
            )
        )

    if min_price is not None:
        out = [p for p in out if float(p.price) >= min_price]

    if sort == "price":
        out.sort(key=lambda p: p.price)
    elif sort == "-price":
        out.sort(key=lambda p: p.price, reverse=True)
    elif sort == "name":
        out.sort(key=lambda p: p.name)

    return out[offset : offset + limit]
