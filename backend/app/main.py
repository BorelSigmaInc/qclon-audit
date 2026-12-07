from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.capabilities import LIVE_API, PURPOSE
from app.core.config import settings
from app.routers import docs_page, gpu_ml, infra, noclone, quantum, ram

app = FastAPI(
    title="QClonAudit",
    version=settings.app_version,
    description=(
        f"{PURPOSE}\n\n"
        "Program: `/` · Evaluation: `/demo` · Manual: `/doc` · OpenAPI page: `/openapi` · "
        "Swagger: `/docs` · Scientific report: `/noclone/report/scientific.md`"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "documentation", "description": "Program pages and instruction manual"},
        {"name": "noclone", "description": "No-cloning evaluation and scientific reports"},
        {"name": "quantum", "description": "Bernstein–Vazirani and QPU demos"},
        {"name": "ram", "description": "Server-side RAM/CPU workloads"},
        {"name": "infra", "description": "Host, Redis, process status"},
        {"name": "gpu", "description": "Optional GPU proxy status"},
    ],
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
app.include_router(noclone.router)
app.include_router(quantum.router)
app.include_router(ram.router)
app.include_router(infra.router)
app.include_router(gpu_ml.router)
docs_page.mount_static(app)


@app.get("/health", tags=["infra"])
def health() -> dict:
    return {
        "status": "ok",
        "service": "QClonAudit",
        "version": settings.app_version,
        "program": "/",
        "demo": "/demo",
        "manual": "/doc",
        "openapi_page": "/openapi",
        "try_api": "/docs",
        "api_map": "/api",
        "scientific_report_json": "/noclone/report/scientific",
        "scientific_report_md": "/noclone/report/scientific.md",
    }


@app.get("/api", tags=["documentation"])
def api_map() -> dict:
    """Short, clean map of every live route."""
    return {
        "purpose": PURPOSE,
        "base": "http://46.224.200.113:8443",
        "start_here": {
            "program": "/",
            "demo": "/demo",
            "manual": "/doc",
            "openapi_page": "/openapi",
            "swagger": "/docs",
            "scientific_report": "/noclone/report/scientific.md",
            "no_cloning": "POST /noclone/send → POST /noclone/attack/clone → GET /noclone/report/{id}",
            "bernstein_vazirani": "POST /quantum/bv",
        },
        "live_routes": LIVE_API,
    }

