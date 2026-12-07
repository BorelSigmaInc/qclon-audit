"""QBER monitor and formal evaluation reporting."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.config import settings
from app.core.nocloning import SessionState
from app.core.qprotocols import adversary_information_proxy, finite_key_bb84_estimate


@dataclass
class MonitorReport:
    session_id: str
    sent: bool
    attacked: bool
    disturbed: bool
    qber: float
    threshold: float
    alarm: bool
    alarms: list[str]
    status: str


def monitor_session(session: SessionState) -> MonitorReport:
    threshold = settings.qber_alarm_threshold
    alarm = session.disturbed and session.qber >= threshold
    if alarm and not any("QBER" in a for a in session.alarms):
        session.alarms.append(f"QBER {session.qber:.3f} exceeds threshold {threshold}")
    if not session.sent:
        status = "idle"
    elif not session.attacked:
        status = "undisturbed_original_transmission"
    elif alarm:
        status = "adversary_signature_detected"
    else:
        status = "disturbance_below_threshold"
    return MonitorReport(
        session_id=session.session_id,
        sent=session.sent,
        attacked=session.attacked,
        disturbed=session.disturbed,
        qber=session.qber,
        threshold=threshold,
        alarm=alarm,
        alarms=list(session.alarms),
        status=status,
    )


def evaluation_report(session: SessionState, monitor: MonitorReport) -> dict:
    """Formal dual-register report for research / evaluation contexts."""
    n = len(session.bits)
    info = adversary_information_proxy(monitor.qber)
    finite = finite_key_bb84_estimate(max(n, 1), monitor.qber)
    return {
        "classification_marking": "RESEARCH EVALUATION ARTIFACT — NOT AN OPERATIONAL ACCREDITATION",
        "executive_summary": (
            "Exact independent replication of unknown non-orthogonal quantum states is excluded "
            "by the no-cloning theorem. Under an intercept-resend adversary model, observed "
            f"QBER={monitor.qber:.4f} against threshold {monitor.threshold:.4f} yields status "
            f"'{monitor.status}'."
        ),
        "technical_analysis": (
            "Protocol: BB84-style prepare-and-measure. Adversary interaction that attempts an "
            "exact independent copy induces basis-mismatch errors with asymptotic expectation "
            "≈25% for unbiased intercept-resend. Measured channel disturbance and information "
            "proxies are reported below. Finite-sample phase-error bounds use Hoeffding "
            "estimators as an evaluation proxy only."
        ),
        "keywords": [
            "No-cloning theorem",
            "Non-orthogonal states",
            "Exact independent copy",
            "Unknown quantum state",
            "Intercept-resend adversary",
            "Quantum bit error rate",
            "Holevo information",
            "Finite-key analysis",
            "Composable security proxy",
            "Undisturbed transmission",
        ],
        "session": {
            "id": session.session_id,
            "signal_slots": n,
            "attacked": session.attacked,
            "disturbed": session.disturbed,
            "qber": session.qber,
            "last_attack": session.last_attack,
            "alarms": session.alarms,
            "status": monitor.status,
        },
        "information_theoretic_proxies": info,
        "finite_key_proxy": finite,
        "citations": [
            "Wootters & Zurek, Nature 299, 802 (1982)",
            "Dieks, Phys. Lett. A 92, 271 (1982)",
            "Bennett & Brassard, BB84 (1984)",
            "Scarani et al., Rev. Mod. Phys. 81, 1301 (2009)",
            "Devetak & Winter, Proc. R. Soc. A 461, 207 (2005)",
        ],
    }


# Backward-compatible alias
def layman_technical_report(session: SessionState, monitor: MonitorReport) -> dict:
    return evaluation_report(session, monitor)
