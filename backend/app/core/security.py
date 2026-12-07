"""QBER monitor and attack alarm helpers."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.config import settings
from app.core.nocloning import SessionState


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
        status = "attack_detected"
    else:
        status = "disturbed_below_threshold"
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


def layman_technical_report(session: SessionState, monitor: MonitorReport) -> dict:
    return {
        "layman": (
            "Imagine sealed letters written in invisible ink that vanish if opened wrong. "
            "An attacker who tries to photocopy the letter before forwarding it must open it, "
            "and the receiver can tell the letter was disturbed."
        ),
        "technical": (
            "By the No-Cloning Theorem, no unitary map produces an exact independent copy of "
            "an unknown non-orthogonal state. A measure-and-resend attack on BB84 induces "
            f"QBER={monitor.qber:.3f} (alarm threshold {monitor.threshold}). "
            f"Session status: {monitor.status}."
        ),
        "keywords": [
            "No-Cloning Theorem",
            "Quantum mechanics",
            "Exact independent copy",
            "Unknown quantum state",
            "Attacker",
            "Photon duplication",
            "Delayed measurement",
            "Undisturbed original transmission",
        ],
        "session": {
            "id": session.session_id,
            "n_photons": len(session.bits),
            "attacked": session.attacked,
            "disturbed": session.disturbed,
            "qber": session.qber,
            "alarms": session.alarms,
        },
        "citations": [
            "Wootters & Zurek, Nature 299, 802 (1982)",
            "Dieks, Phys. Lett. A 92, 271 (1982)",
            "Bennett & Brassard, BB84 (1984)",
        ],
    }
