from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse

router = APIRouter(tags=["documentation"])

_STATIC = Path(__file__).resolve().parent.parent / "static"
_INDEX = _STATIC / "index.html"
_DOC = _STATIC / "doc.html"
_DEMO = _STATIC / "demo.html"


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def landing() -> FileResponse:
    """Product landing page (enterprise-inspired UI, original brand)."""
    return FileResponse(_INDEX, media_type="text/html; charset=utf-8")


@router.get("/demo", response_class=HTMLResponse, include_in_schema=True)
def live_demo() -> FileResponse:
    """Interactive No-Cloning + Bernstein–Vazirani demo application."""
    return FileResponse(_DEMO, media_type="text/html; charset=utf-8")


@router.get("/doc", response_class=HTMLResponse, include_in_schema=True)
def instruction_manual() -> FileResponse:
    """Human instruction manual for QClonAudit (not the OpenAPI Swagger UI)."""
    return FileResponse(_DOC, media_type="text/html; charset=utf-8")
