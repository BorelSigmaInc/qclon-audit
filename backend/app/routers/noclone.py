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
    n: int = Field(default=32, ge=8, le=256)
    seed: int | None = None


class SessionRequest(BaseModel):
    session_id: str


@router.post("/send")
def send_bb84(req: SendRequest) -> dict:
    session = prepare_bb84(n=req.n, seed=req.seed)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "n_photons": len(session.bits),
        "status": "sent",
        "message": "Sender prepared random BB84 states for undisturbed original transmission.",
    }


@router.post("/attack/clone")
def attack_clone(req: SessionRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    attempt = simulate_clone_attack(session)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "allowed": attempt.allowed,
        "reason": attempt.reason,
        "disturbed": attempt.disturbed,
        "qber": attempt.qber,
        "alarm": attempt.alarm,
    }


@router.post("/attack/delay")
def attack_delay(req: SessionRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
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


@router.get("/monitor/{session_id}")
def monitor(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    report = monitor_session(session)
    return report.__dict__


@router.get("/report/{session_id}")
def report(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    return layman_technical_report(session, monitor_session(session))


@router.get("/proof/linearity")
def proof_linearity() -> dict:
    return linearity_contradiction_demo()


@router.post("/proof/exact-clone")
def proof_exact_clone() -> dict:
    orthogonal = exact_clone(ket0())
    unknown_ok = False
    unknown_error = None
    try:
        exact_clone(unknown_nonorthogonal_state(seed=7))
        unknown_ok = True
    except NoCloningViolation as exc:
        unknown_error = str(exc)
    return {
        "orthogonal_clone": {
            "label": orthogonal.label,
            "fidelity": 1.0,
            "allowed": True,
        },
        "unknown_clone": {
            "allowed": unknown_ok,
            "error": unknown_error,
        },
    }
