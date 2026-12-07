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
    noise_level: float = Field(
        default=0.0,
        ge=0.0,
        le=0.3,
        description="Depolarizing noise for tougher demos (0 = ideal)",
    )


@router.post("/bv", summary="Run Bernstein–Vazirani")
def bernstein_vazirani(req: BVRequest) -> dict:
    """Recover a secret bitstring (optional noise for presentation stress)."""
    try:
        result = run_bv(secret=req.secret, shots=req.shots, noise_level=req.noise_level)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "algorithm": "Bernstein-Vazirani",
        "secret": result.secret,
        "measured": result.measured,
        "success": result.success,
        "success_probability": result.success_probability,
        "counts": result.counts,
        "backend": result.backend,
        "shots": result.shots,
        "noise": result.noise,
        "circuit_depth": bernstein_vazirani_circuit(req.secret).depth(),
        "presentation_note": (
            "Ideal Aer recovers secret with one query; raising noise_level simulates tougher hardware."
            if req.noise_level == 0
            else "Noisy mode: majority vote may still succeed; inspect success_probability."
        ),
    }
