from __future__ import annotations

import os
import tempfile
import time

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core.hostinfo import process_snapshot

router = APIRouter(prefix="/ram", tags=["ram"])


class BenchmarkRequest(BaseModel):
    megabytes: int = Field(default=256, ge=1, le=4096, description="Working set size (capped)")
    dtype: str = Field(default="float32", pattern="^(float32|float64)$")


class VectorRequest(BaseModel):
    vectors: int = Field(default=20000, ge=100, le=200000)
    dim: int = Field(default=64, ge=8, le=512)
    queries: int = Field(default=16, ge=1, le=64)


class StreamRequest(BaseModel):
    chunks: int = Field(default=32, ge=1, le=256)
    chunk_mb: int = Field(default=32, ge=1, le=256)


class MemmapRequest(BaseModel):
    megabytes: int = Field(default=128, ge=1, le=1024)


@router.get("/skills")
def list_ram_skills() -> dict:
    from app.core.capabilities import RAM_SKILLS

    return {"tier": "High-RAM", "count": len(RAM_SKILLS), "skills": RAM_SKILLS}


@router.get("/info")
def ram_info() -> dict:
    return process_snapshot()


@router.post("/benchmark")
def ram_benchmark(req: BenchmarkRequest) -> dict:
    """Allocate and touch a NumPy working set — exercises multi-GB RAM on Hetzner."""
    dtype = np.float32 if req.dtype == "float32" else np.float64
    bytes_per = np.dtype(dtype).itemsize
    n = (req.megabytes * 1024 * 1024) // bytes_per
    t0 = time.perf_counter()
    try:
        arr = np.ones(n, dtype=dtype)
        arr *= 1.0001
        checksum = float(arr[:: max(n // 1024, 1)].sum())
        elapsed = time.perf_counter() - t0
        rss = process_snapshot()["ru_maxrss_kb"]
        del arr
    except MemoryError as exc:
        raise HTTPException(status_code=507, detail=str(exc)) from exc
    return {
        "allocated_mb": req.megabytes,
        "dtype": req.dtype,
        "elements": n,
        "checksum": checksum,
        "seconds": round(elapsed, 4),
        "ru_maxrss_kb": rss,
        "status": "ok",
        "guard": "hard-capped at 4096 MB per request to protect co-tenant services",
    }


@router.post("/vector-index")
def vector_index(req: VectorRequest) -> dict:
    """In-RAM dense vector index + brute-force top-1 search."""
    rng = np.random.default_rng(0)
    t0 = time.perf_counter()
    index = rng.standard_normal((req.vectors, req.dim), dtype=np.float32)
    index /= np.linalg.norm(index, axis=1, keepdims=True) + 1e-9
    queries = rng.standard_normal((req.queries, req.dim), dtype=np.float32)
    queries /= np.linalg.norm(queries, axis=1, keepdims=True) + 1e-9
    scores = queries @ index.T
    top = scores.argmax(axis=1).tolist()
    elapsed = time.perf_counter() - t0
    mb = index.nbytes / 1024 / 1024
    del index, queries, scores
    return {
        "vectors": req.vectors,
        "dim": req.dim,
        "queries": req.queries,
        "index_mb": round(mb, 2),
        "top1_indices": top,
        "seconds": round(elapsed, 4),
        "ru_maxrss_kb": process_snapshot()["ru_maxrss_kb"],
    }


@router.post("/stream-sum")
def stream_sum(req: StreamRequest) -> dict:
    """Chunked streaming reduction — backpressure-friendly RAM pattern."""
    total = 0.0
    t0 = time.perf_counter()
    for _ in range(req.chunks):
        n = (req.chunk_mb * 1024 * 1024) // 4
        chunk = np.arange(n, dtype=np.float32)
        total += float(chunk.sum())
        del chunk
    return {
        "chunks": req.chunks,
        "chunk_mb": req.chunk_mb,
        "total_mb_streamed": req.chunks * req.chunk_mb,
        "checksum": total,
        "seconds": round(time.perf_counter() - t0, 4),
        "ru_maxrss_kb": process_snapshot()["ru_maxrss_kb"],
    }


@router.post("/memmap")
def memmap_demo(req: MemmapRequest) -> dict:
    """Disk-backed memmap with sequential touch — RAM-efficient large arrays."""
    n = (req.megabytes * 1024 * 1024) // 4
    fd, path = tempfile.mkstemp(prefix="qclon_memmap_", suffix=".dat")
    os.close(fd)
    try:
        t0 = time.perf_counter()
        mm = np.memmap(path, dtype=np.float32, mode="w+", shape=(n,))
        mm[:] = 1.0
        mm.flush()
        s = float(mm[:: max(n // 2048, 1)].sum())
        elapsed = time.perf_counter() - t0
        del mm
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    return {
        "megabytes": req.megabytes,
        "checksum": s,
        "seconds": round(elapsed, 4),
        "ru_maxrss_kb": process_snapshot()["ru_maxrss_kb"],
        "pattern": "numpy.memmap",
    }
