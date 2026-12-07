from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.core import session_store
from app.core.config import settings
from app.core.nocloning import (
    NoCloningViolation,
    PRESENTATION_SCENARIOS,
    approximate_cloning_bound,
    attempt_to_dict,
    exact_clone,
    ket0,
    linearity_contradiction_demo,
    monte_carlo_attack,
    photon_sweep,
    prepare_bb84,
    run_scenario,
    simulate_delayed_measurement,
    simulate_intercept_resend,
    unknown_nonorthogonal_state,
)
from app.core.security import layman_technical_report, monitor_session

router = APIRouter(prefix="/noclone", tags=["noclone"])


class SendRequest(BaseModel):
    n: int = Field(default=32, ge=8, le=512, description="Number of BB84 photons")
    seed: int | None = Field(default=None, description="Optional RNG seed for reproducibility")


class SessionRequest(BaseModel):
    session_id: str = Field(description="ID returned by /noclone/send")


class AttackRequest(BaseModel):
    session_id: str
    strategy: str = Field(
        default="random",
        description="random | always_Z | always_X | delayed | match_oracle",
    )


class MonteCarloRequest(BaseModel):
    n: int = Field(default=64, ge=8, le=512)
    trials: int = Field(default=30, ge=5, le=200)
    strategy: str = Field(default="random")
    seed: int | None = 0


class SweepRequest(BaseModel):
    sizes: list[int] = Field(default_factory=lambda: [16, 32, 64, 128, 256])
    trials: int = Field(default=20, ge=5, le=100)
    strategy: str = Field(default="random")
    seed: int | None = 0


class ScenarioRequest(BaseModel):
    scenario_id: str
    seed: int | None = 0


@router.get("/scenarios", summary="Presentation scenarios (intro → expert)")
def list_scenarios() -> dict:
    return {
        "count": len(PRESENTATION_SCENARIOS),
        "scenarios": PRESENTATION_SCENARIOS,
        "threshold_default": settings.qber_alarm_threshold,
    }


@router.post("/scenarios/run", summary="Run a tougher presentation scenario")
def scenarios_run(req: ScenarioRequest) -> dict:
    try:
        return run_scenario(req.scenario_id, seed=req.seed)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/send", summary="1. Start BB84 send session")
def send_bb84(req: SendRequest) -> dict:
    session = prepare_bb84(n=req.n, seed=req.seed)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "n_photons": len(session.bits),
        "basis_counts": {
            "Z": session.bases.count("Z"),
            "X": session.bases.count("X"),
        },
        "status": "sent",
        "next": "POST /noclone/attack/advanced with strategy",
    }


@router.post("/attack/clone", summary="2. Attempt illegal exact clone")
def attack_clone(req: SessionRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id — call /noclone/send first")
    attempt = simulate_intercept_resend(session, strategy="random")
    session_store.put(session)
    out = attempt_to_dict(attempt)
    out["session_id"] = session.session_id
    out["next"] = f"GET /noclone/monitor/{session.session_id}"
    return out


@router.post("/attack/advanced", summary="Advanced intercept-resend strategies")
def attack_advanced(req: AttackRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id — call /noclone/send first")
    allowed = {"random", "always_Z", "always_X", "delayed", "match_oracle", "clone"}
    if req.strategy not in allowed:
        raise HTTPException(status_code=400, detail=f"strategy must be one of {sorted(allowed)}")
    attempt = simulate_intercept_resend(session, strategy=req.strategy)
    session_store.put(session)
    out = attempt_to_dict(attempt)
    out["session_id"] = session.session_id
    return out


@router.post("/attack/delay", summary="Delayed-measurement attack")
def attack_delay(req: SessionRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id — call /noclone/send first")
    attempt = simulate_delayed_measurement(session)
    session_store.put(session)
    out = attempt_to_dict(attempt)
    out["session_id"] = session.session_id
    return out


@router.post("/stress/montecarlo", summary="Monte Carlo QBER stress test")
def stress_montecarlo(req: MonteCarloRequest) -> dict:
    return monte_carlo_attack(
        n=req.n,
        trials=req.trials,
        strategy=req.strategy,
        qber_threshold=settings.qber_alarm_threshold,
        seed=req.seed,
    )


@router.post("/stress/sweep", summary="Photon-number sweep stress test")
def stress_sweep(req: SweepRequest) -> dict:
    for n in req.sizes:
        if n < 8 or n > 512:
            raise HTTPException(status_code=400, detail="each size must be 8..512")
    return photon_sweep(
        sizes=req.sizes,
        trials=req.trials,
        strategy=req.strategy,
        qber_threshold=settings.qber_alarm_threshold,
        seed=req.seed,
    )


@router.get("/monitor/{session_id}", summary="3. Check QBER alarm")
def monitor(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    report = monitor_session(session).__dict__
    report["last_attack"] = session.last_attack
    report["history"] = session.history[-5:]
    return report


@router.get("/report/{session_id}", summary="4. Layman + technical report")
def report(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    data = layman_technical_report(session, monitor_session(session))
    data["last_attack"] = session.last_attack
    data["history"] = session.history
    return data


@router.get("/proof/linearity", summary="Linearity contradiction demo")
def proof_linearity() -> dict:
    return linearity_contradiction_demo()


@router.get("/proof/approx-bound", summary="Approximate cloning fidelity bound")
def proof_approx() -> dict:
    return approximate_cloning_bound()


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
