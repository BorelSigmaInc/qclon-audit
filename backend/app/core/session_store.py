"""Session store: Redis when available, in-memory fallback for single-worker/dev."""

from __future__ import annotations

import pickle
from threading import Lock

import redis

from app.core.config import settings
from app.core.nocloning import SessionState

_lock = Lock()
_sessions: dict[str, SessionState] = {}
_redis: redis.Redis | None = None
_redis_checked = False


def _client() -> redis.Redis | None:
    global _redis, _redis_checked
    if _redis_checked:
        return _redis
    _redis_checked = True
    try:
        client = redis.from_url(settings.redis_url, socket_connect_timeout=1)
        client.ping()
        _redis = client
    except Exception:
        _redis = None
    return _redis


def put(session: SessionState) -> SessionState:
    client = _client()
    if client is not None:
        payload = pickle.dumps(session, protocol=pickle.HIGHEST_PROTOCOL)
        client.setex(f"qclon:session:{session.session_id}", 3600, payload)
        return session
    with _lock:
        _sessions[session.session_id] = session
    return session


def get(session_id: str) -> SessionState | None:
    client = _client()
    if client is not None:
        raw = client.get(f"qclon:session:{session_id}")
        if not raw:
            return None
        return pickle.loads(raw)
    with _lock:
        return _sessions.get(session_id)


def clear() -> None:
    client = _client()
    if client is not None:
        for key in client.scan_iter("qclon:session:*"):
            client.delete(key)
        return
    with _lock:
        _sessions.clear()


def store_backend() -> str:
    return "redis" if _client() is not None else "memory"
