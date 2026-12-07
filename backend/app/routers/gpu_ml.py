from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException

from app.core.config import settings

router = APIRouter(prefix="/gpu", tags=["gpu"])


@router.get("/status", summary="GPU proxy status")
async def gpu_status() -> dict:
    """Optional Vast.ai (or other) GPU endpoint. Not required for No-Cloning or BV."""
    if not settings.gpu_endpoint:
        return {
            "configured": False,
            "status": "not_configured",
            "message": "GPU is optional. Set GPU_ENDPOINT to enable the proxy.",
        }
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{settings.gpu_endpoint.rstrip('/')}/health")
            return {
                "configured": True,
                "status": "up" if resp.status_code == 200 else "degraded",
                "upstream_status": resp.status_code,
            }
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"GPU endpoint unreachable: {exc}") from exc
