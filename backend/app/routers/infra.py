from __future__ import annotations

import redis
from fastapi import APIRouter, HTTPException

from app.core.capabilities import full_catalog
from app.core.config import settings
from app.core.hostinfo import host_snapshot, process_snapshot

router = APIRouter(tags=["infra"])


@router.get("/capabilities")
def capabilities() -> dict:
    return full_catalog()


@router.get("/infra/host")
def infra_host() -> dict:
    snap = host_snapshot()
    snap["qclon_limits"] = {
        "redis_url_configured": bool(settings.redis_url),
        "gpu_endpoint_configured": bool(settings.gpu_endpoint),
        "ibm_token_configured": bool(settings.ibm_token),
        "qber_alarm_threshold": settings.qber_alarm_threshold,
    }
    return snap


@router.get("/infra/process")
def infra_process() -> dict:
    return process_snapshot()


@router.get("/infra/redis")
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
