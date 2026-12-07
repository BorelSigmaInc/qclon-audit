from __future__ import annotations

import platform
import resource

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/ram", tags=["ram"])


class AllocRequest(BaseModel):
    megabytes: int = Field(default=64, ge=1, le=512)


@router.get("/skills")
def list_ram_skills() -> dict:
    return {
        "tier": "High-RAM",
        "count": 30,
        "skills": [
            "Redis cache",
            "Pandas big",
            "Polars",
            "Dask",
            "Ray",
            "Local Spark",
            "Arrow/Parquet",
            "DuckDB",
            "np.memmap",
            "Chunked streams",
            "LLM context mgmt",
            "In-RAM vector index",
            "Feature store",
            "Prefetch",
            "Zero-copy",
            "LRU",
            "tracemalloc",
            "memory_profiler",
            "Streaming JSON",
            "NATS/RabbitMQ",
            "Postgres tuned",
            "SQLite-memory",
            "Kafka",
            "Object-store cache",
            "Edge cache",
            "Redis cluster",
            "Celery",
            "Uvicorn workers",
            "Async batch",
            "Backpressure",
        ],
    }


@router.get("/info")
def ram_info() -> dict:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return {
        "platform": platform.platform(),
        "ru_maxrss_kb": usage.ru_maxrss,
        "note": "ru_maxrss units are KB on Linux",
    }


@router.post("/alloc-demo")
def alloc_demo(req: AllocRequest) -> dict:
    """Bounded allocation demo — capped so we never pressure shared Hetzner hosts."""
    try:
        arr = np.zeros((req.megabytes, 1024, 128), dtype=np.float32)  # ~MB
        checksum = float(arr.sum())
        del arr
    except MemoryError as exc:
        raise HTTPException(status_code=507, detail=str(exc)) from exc
    return {
        "allocated_mb": req.megabytes,
        "checksum": checksum,
        "status": "ok",
        "guard": "hard-capped at 512 MB per request to protect co-tenant services",
    }
