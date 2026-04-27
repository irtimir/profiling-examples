import asyncio
import logging
import os
import random

from fastapi import FastAPI, HTTPException

logger = logging.getLogger("supplier")
logging.basicConfig(level=logging.INFO)

CAPACITY = int(os.getenv("SUPPLIER_CAPACITY", "20"))
LATENCY_MS = int(os.getenv("SUPPLIER_LATENCY_MS", "120"))
LATENCY_JITTER_MS = int(os.getenv("SUPPLIER_LATENCY_JITTER_MS", "40"))

app = FastAPI(title="Supplier (mock)")
_inflight = 0
_inflight_lock = asyncio.Lock()
_total_requests = 0
_total_overloaded = 0


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "capacity": CAPACITY,
        "inflight": _inflight,
        "total": _total_requests,
        "overloaded_total": _total_overloaded,
    }


@app.get("/availability/{sku}")
async def availability(sku: str) -> dict:
    global _inflight, _total_requests, _total_overloaded
    async with _inflight_lock:
        _total_requests += 1
        if _inflight >= CAPACITY:
            _total_overloaded += 1
            logger.warning("overloaded: inflight=%s capacity=%s", _inflight, CAPACITY)
            raise HTTPException(503, "supplier overloaded")
        _inflight += 1

    try:
        delay_ms = LATENCY_MS + random.randint(-LATENCY_JITTER_MS, LATENCY_JITTER_MS)
        await asyncio.sleep(max(delay_ms, 1) / 1000)
        seed = sum(ord(c) for c in sku)
        return {
            "sku": sku,
            "available": seed % 7 != 0,
            "quantity": (seed * 13) % 200,
        }
    finally:
        async with _inflight_lock:
            _inflight -= 1
