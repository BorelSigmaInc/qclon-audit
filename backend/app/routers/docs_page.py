from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

router = APIRouter(tags=["documentation"])

_STATIC = Path(__file__).resolve().parent.parent / "static"
_INDEX = _STATIC / "index.html"
_DOC = _STATIC / "doc.html"
_DEMO = _STATIC / "demo.html"
_OPENAPI = _STATIC / "openapi.html"


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def landing() -> FileResponse:
    """QClonAudit program overview."""
    return FileResponse(_INDEX, media_type="text/html; charset=utf-8")


@router.get("/demo", response_class=HTMLResponse, include_in_schema=True)
def live_demo() -> FileResponse:
    """Interactive protocol evaluation console."""
    return FileResponse(_DEMO, media_type="text/html; charset=utf-8")


@router.get("/doc", response_class=HTMLResponse, include_in_schema=True)
def instruction_manual() -> FileResponse:
    """Instruction manual with mathematical background and workflows."""
    return FileResponse(_DOC, media_type="text/html; charset=utf-8")


@router.get("/openapi", response_class=HTMLResponse, include_in_schema=True)
def openapi_reference() -> FileResponse:
    """Human OpenAPI reference page (same shell as program/demo/manual)."""
    return FileResponse(_OPENAPI, media_type="text/html; charset=utf-8")


def mount_static(app) -> None:
    """Serve shared CSS/JS assets under /static without conflicting with page routes."""
    app.mount("/static", StaticFiles(directory=str(_STATIC)), name="qclon_static")
