from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel, Field

from app.core import session_store
from app.core.config import settings
from app.core.nocloning import (
    NoCloningViolation,
    PRESENTATION_SCENARIOS,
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
from app.core.qprotocols import (
    adversary_information_proxy,
    approximate_clone_fidelity,
    chsh_bell_test,
    finite_key_bb84_estimate,
    helstrom_discrimination,
)
from app.core.scientific_report import build_scientific_dossier, dossier_to_markdown
from app.core.security import evaluation_report, monitor_session

router = APIRouter(prefix="/noclone", tags=["noclone"])


class SendRequest(BaseModel):
    n: int = Field(default=64, ge=8, le=512)
    seed: int | None = None


class SessionRequest(BaseModel):
    session_id: str


class AttackRequest(BaseModel):
    session_id: str
    strategy: str = Field(default="random")


class MonteCarloRequest(BaseModel):
    n: int = Field(default=128, ge=8, le=512)
    trials: int = Field(default=40, ge=5, le=200)
    strategy: str = Field(default="random")
    seed: int | None = 0


class SweepRequest(BaseModel):
    sizes: list[int] = Field(default_factory=lambda: [16, 32, 64, 128, 256, 512])
    trials: int = Field(default=25, ge=5, le=100)
    strategy: str = Field(default="random")
    seed: int | None = 0


class ScenarioRequest(BaseModel):
    scenario_id: str
    seed: int | None = 0


class FiniteKeyRequest(BaseModel):
    n_sifted: int = Field(default=256, ge=8, le=100000)
    qber: float = Field(default=0.25, ge=0.0, le=0.5)
    failure_probability: float = Field(default=1e-10, gt=0, lt=1)


@router.get("/scenarios")
def list_scenarios() -> dict:
    return {
        "count": len(PRESENTATION_SCENARIOS),
        "scenarios": PRESENTATION_SCENARIOS,
        "abort_threshold": settings.qber_alarm_threshold,
        "marking": "RESEARCH EVALUATION ARTIFACT",
    }


@router.post("/scenarios/run")
def scenarios_run(req: ScenarioRequest) -> dict:
    try:
        out = run_scenario(req.scenario_id, seed=req.seed)
        out["marking"] = "RESEARCH EVALUATION ARTIFACT — NOT OPERATIONAL ACCREDITATION"
        return out
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/send")
def send_bb84(req: SendRequest) -> dict:
    session = prepare_bb84(n=req.n, seed=req.seed)
    session_store.put(session)
    return {
        "session_id": session.session_id,
        "signal_slots": len(session.bits),
        "basis_counts": {"Z": session.bases.count("Z"), "X": session.bases.count("X")},
        "status": "undisturbed_original_transmission",
    }


@router.post("/attack/clone")
def attack_clone(req: SessionRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    attempt = simulate_intercept_resend(session, strategy="random")
    session_store.put(session)
    out = attempt_to_dict(attempt)
    out["session_id"] = session.session_id
    out["information_proxy"] = adversary_information_proxy(attempt.qber or 0.0)
    return out


@router.post("/attack/advanced")
def attack_advanced(req: AttackRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    allowed = {"random", "always_Z", "always_X", "delayed", "match_oracle", "clone"}
    if req.strategy not in allowed:
        raise HTTPException(status_code=400, detail=f"strategy must be one of {sorted(allowed)}")
    attempt = simulate_intercept_resend(session, strategy=req.strategy)
    session_store.put(session)
    out = attempt_to_dict(attempt)
    out["session_id"] = session.session_id
    out["information_proxy"] = adversary_information_proxy(attempt.qber or 0.0)
    return out


@router.post("/attack/delay")
def attack_delay(req: SessionRequest) -> dict:
    session = session_store.get(req.session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    attempt = simulate_delayed_measurement(session)
    session_store.put(session)
    out = attempt_to_dict(attempt)
    out["session_id"] = session.session_id
    return out


@router.post("/stress/montecarlo")
def stress_montecarlo(req: MonteCarloRequest) -> dict:
    return monte_carlo_attack(
        n=req.n,
        trials=req.trials,
        strategy=req.strategy,
        qber_threshold=settings.qber_alarm_threshold,
        seed=req.seed,
    )


@router.post("/stress/sweep")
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


@router.post("/analysis/finite-key")
def analysis_finite_key(req: FiniteKeyRequest) -> dict:
    return finite_key_bb84_estimate(req.n_sifted, req.qber, req.failure_probability)


@router.get("/monitor/{session_id}")
def monitor(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    report = monitor_session(session).__dict__
    report["last_attack"] = session.last_attack
    report["history"] = session.history[-8:]
    report["information_proxy"] = adversary_information_proxy(session.qber)
    return report


@router.get("/report/scientific", summary="Aggregated scientific evaluation dossier (JSON)")
def scientific_report_json(seed: int = Query(default=11, ge=0, le=10_000_000)) -> dict:
    """Run the core measurement battery and return precise numeric facts as JSON."""
    return build_scientific_dossier(seed=seed)


@router.get(
    "/report/scientific.md",
    summary="Downloadable scientific report (Markdown)",
    response_class=PlainTextResponse,
)
def scientific_report_markdown(seed: int = Query(default=11, ge=0, le=10_000_000)) -> Response:
    """Download a Markdown scientific report with precise measurements."""
    dossier = build_scientific_dossier(seed=seed)
    body = dossier_to_markdown(dossier)
    filename = f"QClonAudit_scientific_report_seed{seed}.md"
    return Response(
        content=body,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get(
    "/report/scientific.txt",
    summary="Downloadable scientific report (plain text)",
    response_class=PlainTextResponse,
)
def scientific_report_text(seed: int = Query(default=11, ge=0, le=10_000_000)) -> Response:
    """Download a plain-text scientific report with precise measurements."""
    dossier = build_scientific_dossier(seed=seed)
    body = dossier_to_markdown(dossier)
    filename = f"QClonAudit_scientific_report_seed{seed}.txt"
    return Response(
        content=body,
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/report/{session_id}")
def report(session_id: str) -> dict:
    session = session_store.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Unknown session_id")
    return evaluation_report(session, monitor_session(session))


@router.get("/proof/linearity")
def proof_linearity() -> dict:
    return linearity_contradiction_demo()


@router.get("/proof/bh-cloner")
def proof_bh() -> dict:
    return approximate_clone_fidelity(samples=32, seed=0)


@router.get("/proof/helstrom")
def proof_helstrom() -> dict:
    return helstrom_discrimination()


@router.get("/proof/chsh")
def proof_chsh() -> dict:
    return chsh_bell_test(shots=2048, seed=0)


@router.get("/proof/approx-bound")
def proof_approx() -> dict:
    # Analytic ceiling retained for quick reference
    return {
        "protocol": "Universal approximate cloning ceiling",
        "universal_approx_clone_fidelity_max": 5.0 / 6.0,
        "exact_clone_allowed_for_unknown": False,
        "evaluation_note": "Exact independent copy of unknown pure states is forbidden; 5/6 is the universal 1→2 fidelity ceiling.",
        "references": ["Bužek & Hillery, Phys. Rev. A 54, 1844 (1996)"],
    }


@router.post("/proof/exact-clone")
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
        "computational_basis_repreparation": {
            "label": orthogonal.label,
            "fidelity": 1.0,
            "permitted": True,
        },
        "unknown_state_exact_clone": {
            "permitted": unknown_ok,
            "error": unknown_error,
        },
    }
