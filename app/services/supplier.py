import requests

from app.config import settings


def fetch_availability(sku: str) -> dict:
    resp = requests.get(f"{settings.supplier_url}/availability/{sku}", timeout=10)
    resp.raise_for_status()
    return resp.json()


async def check_many(skus: list[str]) -> list[dict]:
    results: list[dict] = []
    for sku in skus:
        results.append(fetch_availability(sku))
    return results
