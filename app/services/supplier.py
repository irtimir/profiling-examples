import asyncio
import os

import httpx

from app.config import settings

_client = httpx.AsyncClient(timeout=10.0)
_semaphore = asyncio.Semaphore(int(os.getenv("SUPPLIER_MAX_INFLIGHT", "8")))


async def fetch_availability(sku: str) -> dict:
    async with _semaphore:
        resp = await _client.get(f"{settings.supplier_url}/availability/{sku}")
        resp.raise_for_status()
        return resp.json()


async def check_many(skus: list[str]) -> list[dict]:
    return list(await asyncio.gather(*(fetch_availability(sku) for sku in skus)))
