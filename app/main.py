from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.api import cart, checkout, export, products
from app.config import settings
from app.db.models import Base
from app.db.session import engine
from app.debug import tracemalloc_endpoint
from app.telemetry import setup_telemetry


@asynccontextmanager
async def lifespan(_app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    if settings.seed_on_startup:
        from scripts.seed import seed_if_empty

        await seed_if_empty()

    yield

    await engine.dispose()


app = FastAPI(title="Profiling Demo Shop", lifespan=lifespan)

app.include_router(products.router)
app.include_router(export.router)
app.include_router(cart.router)
app.include_router(checkout.router)
app.include_router(tracemalloc_endpoint.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)
setup_telemetry(app, engine)
