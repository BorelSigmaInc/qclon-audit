"""In-memory session store (swap for Redis in multi-worker prod)."""

from __future__ import annotations

from threading import Lock

from app.core.nocloning import SessionState

_lock = Lock()
_sessions: dict[str, SessionState] = {}


def put(session: SessionState) -> SessionState:
    with _lock:
        _sessions[session.session_id] = session
    return session


def get(session_id: str) -> SessionState | None:
    with _lock:
        return _sessions.get(session_id)


def clear() -> None:
    with _lock:
        _sessions.clear()
