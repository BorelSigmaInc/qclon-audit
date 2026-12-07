from __future__ import annotations

import redis
from fastapi import APIRouter, HTTPException

from app.core.capabilities import full_catalog
from app.core.config import settings
from app.core.hostinfo import host_snapshot, process_snapshot
from app.core.session_store import store_backend

router = APIRouter(tags=["infra"])


@router.get("/capabilities", summary="Live API + roadmap catalog")
def capabilities() -> dict:
    data = full_catalog()
    data["session_store"] = store_backend()
    return data


@router.get("/infra/host", summary="Hetzner host CPU/RAM")
def infra_host() -> dict:
    snap = host_snapshot()
    snap["config"] = {
        "redis": bool(settings.redis_url),
        "gpu_endpoint": bool(settings.gpu_endpoint),
        "ibm_token": bool(settings.ibm_token),
        "qber_threshold": settings.qber_alarm_threshold,
        "session_store": store_backend(),
    }
    return snap


@router.get("/infra/process", summary="API process memory")
def infra_process() -> dict:
    return process_snapshot()


@router.get("/infra/redis", summary="Redis cache status")
def infra_redis() -> dict:
    try:
        client = redis.from_url(settings.redis_url, socket_connect_timeout=2)
        pong = client.ping()
        info = client.info(section="memory")
        client.set("qclon:infra:ping", "1", ex=60)
        return {
            "ok": bool(pong),
            "used_memory_human": info.get("used_memory_human"),
            "maxmemory_human": info.get("maxmemory_human"),
            "maxmemory_policy": info.get("maxmemory_policy"),
        }
    except redis.RedisError as exc:
        raise HTTPException(status_code=503, detail=f"Redis unavailable: {exc}") from exc
