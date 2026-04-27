import httpx

from app.config import settings

_client = httpx.AsyncClient(timeout=10.0)


async def fetch_availability(sku: str) -> dict:
    resp = await _client.get(f"{settings.supplier_url}/availability/{sku}")
    resp.raise_for_status()
    return resp.json()


async def check_many(skus: list[str]) -> list[dict]:
    results: list[dict] = []
    for sku in skus:
        results.append(await fetch_availability(sku))
    return results
