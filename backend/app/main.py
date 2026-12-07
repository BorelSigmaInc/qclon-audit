from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.routers import docs_page, gpu_ml, infra, noclone, quantum, ram

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "QClonAudit: No-Cloning audit + Bernstein–Vazirani hybrid backend "
        "(QPU Aer, high-RAM/CPU on Hetzner, optional GPU proxy). "
        "Human manual: GET /doc · OpenAPI: /docs"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(docs_page.router)
app.include_router(infra.router)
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
        "tiers": ["quantum", "noclone", "ram", "gpu", "infra"],
        "manual": "/doc",
        "openapi_ui": "/docs",
    }


@app.get("/")
def root() -> RedirectResponse:
    return RedirectResponse(url="/doc")
