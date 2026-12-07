from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core.bv import bernstein_vazirani_circuit, run_bv

router = APIRouter(prefix="/quantum", tags=["quantum"])


class BVRequest(BaseModel):
    secret: str = Field(default="1011", pattern=r"^[01]{1,16}$")
    shots: int = Field(default=1024, ge=1, le=8192)


@router.get("/skills")
def list_qpu_skills() -> dict:
    return {
        "tier": "QPU",
        "count": 30,
        "skills": [
            "Bernstein-Vazirani",
            "Deutsch-Jozsa",
            "Grover",
            "QFT",
            "Phase estimation",
            "VQE",
            "QAOA",
            "Teleportation",
            "Superdense coding",
            "BB84",
            "E91",
            "No-Cloning demo",
            "Bell prep",
            "GHZ prep",
            "CHSH",
            "QRNG",
            "State tomography",
            "Randomized benchmarking",
            "Zero-noise extrapolation",
            "Readout error mitigation",
            "Transpiler levels",
            "Qubit routing",
            "Pauli twirling",
            "Dynamical decoupling",
            "Pulse control",
            "Quantum kernels",
            "Amplitude estimation",
            "Hamiltonian simulation",
            "Quantum walks",
            "QSVM",
        ],
        "note": "Aer simulator is default on Hetzner; IBM hardware reserved for ≤3 min budget runs.",
    }


@router.post("/bv")
def bernstein_vazirani(req: BVRequest) -> dict:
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
