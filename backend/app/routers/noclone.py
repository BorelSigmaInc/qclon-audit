from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core import session_store
from app.core.nocloning import (
    NoCloningViolation,
    exact_clone,
    ket0,
    linearity_contradiction_demo,
    prepare_bb84,
    simulate_clone_attack,
    simulate_delayed_measurement,
    unknown_nonorthogonal_state,
)
from app.core.security import layman_technical_report, monitor_session

router = APIRouter(prefix="/noclone", tags=["noclone"])


class SendRequest(BaseModel):
    n: int = Field(default=32, ge=8, le=256, description="Number of BB84 photons")
    seed: int | None = Field(default=None, description="Optional RNG seed for reproducibility")


class SessionRequest(BaseModel):
    session_id: str = Field(description="ID returned by /noclone/send")


@router.post("/send", summary="1. Start BB84 send session")
def send_bb84(req: SendRequest) -> dict:
    """Prepare random BB84 states (undisturbed original transmission)."""
    session = prepare_bb84(n=req.n, seed=req.seed)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "n_photons": len(session.bits),
        "status": "sent",
        "next": "POST /noclone/attack/clone with this session_id",
    }


@router.post("/attack/clone", summary="2. Attempt illegal exact clone")
def attack_clone(req: SessionRequest) -> dict:
    """Exact independent copy is forbidden; measure-and-resend raises QBER."""
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id — call /noclone/send first")
    attempt = simulate_clone_attack(session)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "allowed": attempt.allowed,
        "reason": attempt.reason,
        "disturbed": attempt.disturbed,
        "qber": attempt.qber,
        "alarm": attempt.alarm,
        "next": f"GET /noclone/monitor/{session.session_id}",
    }


@router.post("/attack/delay", summary="Delayed-measurement attack")
def attack_delay(req: SessionRequest) -> dict:
    """Delayed measurement still requires interaction → disturbance."""
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id — call /noclone/send first")
    attempt = simulate_delayed_measurement(session)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "allowed": attempt.allowed,
        "reason": attempt.reason,
        "disturbed": attempt.disturbed,
        "qber": attempt.qber,
        "alarm": attempt.alarm,
    }


@router.get("/monitor/{session_id}", summary="3. Check QBER alarm")
def monitor(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    return monitor_session(session).__dict__


@router.get("/report/{session_id}", summary="4. Layman + technical report")
def report(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    return layman_technical_report(session, monitor_session(session))


@router.get("/proof/linearity", summary="Linearity contradiction demo")
def proof_linearity() -> dict:
    return linearity_contradiction_demo()


@router.post("/proof/exact-clone", summary="Orthogonal OK / unknown blocked")
def proof_exact_clone() -> dict:
    orthogonal = exact_clone(ket0())
    unknown_error = None
    try:
        exact_clone(unknown_nonorthogonal_state(seed=7))
        unknown_ok = True
    except NoCloningViolation as exc:
        unknown_ok = False
        unknown_error = str(exc)
    return {
        "orthogonal_clone": {"label": orthogonal.label, "fidelity": 1.0, "allowed": True},
        "unknown_clone": {"allowed": unknown_ok, "error": unknown_error},
    }
