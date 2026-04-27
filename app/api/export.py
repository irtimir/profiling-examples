from fastapi import APIRouter, Depends, Response
from memory_profiler import profile  # noqa: F401
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Category, Product
from app.db.session import get_session

router = APIRouter(prefix="/products", tags=["products"])

_export_cache: dict[str, list[dict]] = {}



@profile
def _materialise_rows(rows: list[Product]) -> list[dict]:
    return [
        {
            "id": r.id,
            "sku": r.sku,
            "name": r.name,
            "price": float(r.base_price),
            "stock": r.stock,
        }
        for r in rows
    ]


@profile
def _render_csv(rows: list[dict]) -> str:
    output = "id,sku,name,price,stock\n"
    for row in rows:
        output += f"{row['id']},{row['sku']},{row['name']},{row['price']},{row['stock']}\n"
    return output


@router.get("/export.csv")
async def export_products_csv(
    category: str | None = None,
    session: AsyncSession = Depends(get_session),
) -> Response:
    cache_key = f"products:{category or 'all'}"
    if cache_key not in _export_cache:
        stmt = select(Product)
        if category:
            cat_id = (
                await session.execute(
                    select(Category.id).where(Category.slug == category)
                )
            ).scalar_one_or_none()
            if cat_id is None:
                return Response(content="id,sku,name,price,stock\n", media_type="text/csv")
            stmt = stmt.where(Product.category_id == cat_id)

        rows = list((await session.execute(stmt)).scalars().all())
        _export_cache[cache_key] = _materialise_rows(rows)

    output = _render_csv(_export_cache[cache_key])
    return Response(content=output, media_type="text/csv")
