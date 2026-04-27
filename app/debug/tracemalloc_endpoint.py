import tracemalloc

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/debug/tracemalloc", tags=["debug"])

_baseline: tracemalloc.Snapshot | None = None


@router.post("/start")
def start() -> dict:
    if not tracemalloc.is_tracing():
        tracemalloc.start(25)
    return {"tracing": True}


@router.post("/stop")
def stop() -> dict:
    global _baseline
    if tracemalloc.is_tracing():
        tracemalloc.stop()
    _baseline = None
    return {"tracing": False}


@router.get("/snapshot")
def snapshot() -> dict:
    global _baseline
    if not tracemalloc.is_tracing():
        raise HTTPException(400, "tracemalloc is not running; POST /debug/tracemalloc/start first")

    snap = tracemalloc.take_snapshot()
    snap = snap.filter_traces(
        (
            tracemalloc.Filter(False, "<frozen *>"),
            tracemalloc.Filter(False, "*tracemalloc*"),
        )
    )

    if _baseline is None:
        _baseline = snap
        return {"baseline": True}

    diff = snap.compare_to(_baseline, "traceback")
    top = []
    for stat in diff[:10]:
        frames = [f"{f.filename}:{f.lineno}" for f in stat.traceback]
        top.append(
            {
                "size_diff_kb": stat.size_diff / 1024,
                "size_kb": stat.size / 1024,
                "count_diff": stat.count_diff,
                "traceback": frames,
            }
        )
    return {"top_allocators_by_size_diff": top}
