from fastapi import APIRouter
from opentelemetry import trace

from app.schemas import AvailabilityCheckIn, AvailabilityCheckOut, AvailabilityResult
from app.services.supplier import check_many

router = APIRouter(prefix="/checkout", tags=["checkout"])
tracer = trace.get_tracer(__name__)


@router.post("/availability", response_model=AvailabilityCheckOut)
async def check_availability(payload: AvailabilityCheckIn) -> AvailabilityCheckOut:
    with tracer.start_as_current_span("checkout.availability") as span:
        span.set_attribute("checkout.sku_count", len(payload.skus))
        span.set_attribute("checkout.first_sku", payload.skus[0] if payload.skus else "")

        raw = await check_many(payload.skus)

        span.set_attribute("checkout.available_count", sum(1 for r in raw if r["available"]))
        return AvailabilityCheckOut(
            items=[
                AvailabilityResult(
                    sku=item["sku"],
                    available=item["available"],
                    quantity=item["quantity"],
                )
                for item in raw
            ]
        )
