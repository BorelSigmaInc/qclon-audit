from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core.bv import bernstein_vazirani_circuit, run_bv

router = APIRouter(prefix="/quantum", tags=["quantum"])


class BVRequest(BaseModel):
    secret: str = Field(
        default="1011",
        pattern=r"^[01]{1,16}$",
        description="Hidden bitstring to recover (0/1 only)",
    )
    shots: int = Field(default=1024, ge=1, le=8192)


@router.post("/bv", summary="Run Bernstein–Vazirani")
def bernstein_vazirani(req: BVRequest) -> dict:
    """Recover a secret bitstring with one oracle query (Aer simulator)."""
    try:
        result = run_bv(secret=req.secret, shots=req.shots)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "algorithm": "Bernstein-Vazirani",
        "secret": result.secret,
        "measured": result.measured,
        "success": result.success,
        "counts": result.counts,
        "backend": result.backend,
        "shots": result.shots,
        "circuit_depth": bernstein_vazirani_circuit(req.secret).depth(),
    }
