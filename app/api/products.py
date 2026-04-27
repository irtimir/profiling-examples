from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.schemas import ProductOut
from app.services.catalog import list_products

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
async def get_products(
    category: str | None = None,
    min_price: float | None = None,
    sort: str = Query("price", pattern="^-?(price|name)$"),
    limit: int = Query(50, le=500),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
) -> list[ProductOut]:
    return await list_products(
        session,
        category=category,
        min_price=min_price,
        sort=sort,
        limit=limit,
        offset=offset,
    )
