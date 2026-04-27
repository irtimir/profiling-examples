from __future__ import annotations

import asyncio
import logging
import random
from decimal import Decimal

from faker import Faker
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.models import Category, Product, ProductTag, PromoCode, Tag
from app.db.session import SessionLocal, engine
from app.db.models import Base

logger = logging.getLogger("seed")
logging.basicConfig(level=logging.INFO)

fake = Faker()


PROMO_CODES = [
    ("WELCOME10", 10),
    ("BLACKFRIDAY", 25),
    ("SUMMER15", 15),
    ("VIP30", 30),
]


async def _ensure_schema() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def _has_data(session: AsyncSession) -> bool:
    count = (await session.execute(select(func.count(Product.id)))).scalar_one()
    return count > 0


async def _seed_categories(session: AsyncSession, n: int) -> list[Category]:
    cats = []
    for i in range(n):
        c = Category(slug=f"cat-{i:04d}", name=fake.unique.word().capitalize() + f" {i}")
        cats.append(c)
    session.add_all(cats)
    await session.flush()
    return cats


async def _seed_tags(session: AsyncSession, n: int) -> list[Tag]:
    tags = [Tag(name=f"tag-{i:03d}-{fake.unique.word()}") for i in range(n)]
    session.add_all(tags)
    await session.flush()
    return tags


async def _seed_products(
    session: AsyncSession, *, products_n: int, categories: list[Category], tags: list[Tag]
) -> None:
    batch_size = 1000
    for batch_start in range(0, products_n, batch_size):
        batch = []
        assoc = []
        for i in range(batch_start, min(batch_start + batch_size, products_n)):
            cat = random.choice(categories)
            price = Decimal(str(round(random.uniform(1.0, 999.0), 2)))
            p = Product(
                sku=f"SKU-{i:07d}",
                name=fake.sentence(nb_words=3).rstrip("."),
                description=fake.paragraph(nb_sentences=3),
                base_price=price,
                stock=random.randint(0, 500),
                category_id=cat.id,
            )
            batch.append(p)
        session.add_all(batch)
        await session.flush()

        for p in batch:
            for t in random.sample(tags, k=random.randint(1, 4)):
                assoc.append(ProductTag(product_id=p.id, tag_id=t.id))
        session.add_all(assoc)
        await session.commit()
        logger.info("seeded %s/%s products", batch_start + len(batch), products_n)


async def _seed_promos(session: AsyncSession) -> None:
    session.add_all([PromoCode(code=c, discount_pct=p) for c, p in PROMO_CODES])
    await session.commit()


async def seed() -> None:
    await _ensure_schema()
    async with SessionLocal() as session:
        cats = await _seed_categories(session, settings.seed_categories)
        tags = await _seed_tags(session, settings.seed_tags)
        await session.commit()
        await _seed_products(
            session,
            products_n=settings.seed_products,
            categories=cats,
            tags=tags,
        )
        await _seed_promos(session)
    logger.info("seed complete")


async def seed_if_empty() -> None:
    await _ensure_schema()
    async with SessionLocal() as session:
        if await _has_data(session):
            logger.info("DB already has products; skipping seed")
            return
    await seed()


if __name__ == "__main__":
    asyncio.run(seed())
