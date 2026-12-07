from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import gpu_ml, noclone, quantum, ram

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "QClonAudit: Bernstein–Vazirani hybrid backend with No-Cloning audit, "
        "QPU (Aer), GPU proxy, and high-RAM demos."
    ),
)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(quantum.router)
app.include_router(noclone.router)
app.include_router(ram.router)
app.include_router(gpu_ml.router)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "tiers": ["quantum", "noclone", "ram", "gpu"],
    }


@app.get("/")
def root() -> dict:
    return {
        "service": settings.app_name,
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "bv": "POST /quantum/bv",
            "noclone_send": "POST /noclone/send",
            "noclone_clone": "POST /noclone/attack/clone",
            "noclone_monitor": "GET /noclone/monitor/{session_id}",
            "noclone_report": "GET /noclone/report/{session_id}",
        },
    }
