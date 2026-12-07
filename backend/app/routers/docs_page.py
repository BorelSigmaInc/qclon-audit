from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse

router = APIRouter(tags=["documentation"])

_DOC_PATH = Path(__file__).resolve().parent.parent / "static" / "doc.html"


@router.get("/doc", response_class=HTMLResponse, include_in_schema=True)
def instruction_manual() -> FileResponse:
    """Human instruction manual for QClonAudit (not the OpenAPI Swagger UI)."""
    return FileResponse(_DOC_PATH, media_type="text/html; charset=utf-8")
