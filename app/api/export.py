from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from app.db.models import Category, Product
from app.db.session import SessionLocal

router = APIRouter(prefix="/products", tags=["products"])


async def _stream_csv(category: str | None) -> AsyncIterator[str]:
    async with SessionLocal() as session:
        yield "id,sku,name,price,stock\n"
        stmt = select(Product)
        if category:
            cat_id = (
                await session.execute(select(Category.id).where(Category.slug == category))
            ).scalar_one_or_none()
            if cat_id is None:
                return
            stmt = stmt.where(Product.category_id == cat_id)
        result = await session.stream_scalars(stmt.execution_options(yield_per=500))
        async for row in result:
            name = row.name.replace(",", " ")
            yield f"{row.id},{row.sku},{name},{row.base_price},{row.stock}\n"


@router.get("/export.csv")
async def export_products_csv(category: str | None = None) -> StreamingResponse:
    return StreamingResponse(_stream_csv(category), media_type="text/csv")
