"""No-Cloning theorem engine: exact independent copy of unknown states is impossible."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import numpy as np


class NoCloningViolation(Exception):
    """Raised when an exact independent clone of an unknown non-orthogonal state is requested."""


class StateKind(str, Enum):
    COMPUTATIONAL = "computational"  # known orthogonal basis
    UNKNOWN = "unknown"  # non-orthogonal / BB84-style unknown


@dataclass
class QuantumState:
    label: str
    vector: np.ndarray
    kind: StateKind
    basis: str = "Z"

    def fidelity(self, other: "QuantumState") -> float:
        return float(np.abs(np.vdot(self.vector, other.vector)) ** 2)


@dataclass
class CloneAttempt:
    allowed: bool
    reason: str
    fidelity: float | None = None
    disturbed: bool = False
    qber: float | None = None
    alarm: bool = False


@dataclass
class SessionState:
    session_id: str
    bits: list[int] = field(default_factory=list)
    bases: list[str] = field(default_factory=list)
    sent: bool = False
    attacked: bool = False
    disturbed: bool = False
    qber: float = 0.0
    alarms: list[str] = field(default_factory=list)


def ket0() -> QuantumState:
    return QuantumState("|0>", np.array([1.0, 0.0], dtype=complex), StateKind.COMPUTATIONAL, "Z")


def ket1() -> QuantumState:
    return QuantumState("|1>", np.array([0.0, 1.0], dtype=complex), StateKind.COMPUTATIONAL, "Z")


def ket_plus() -> QuantumState:
    return QuantumState("|+>", np.array([1.0, 1.0], dtype=complex) / np.sqrt(2), StateKind.UNKNOWN, "X")


def ket_minus() -> QuantumState:
    return QuantumState("|->", np.array([1.0, -1.0], dtype=complex) / np.sqrt(2), StateKind.UNKNOWN, "X")


def unknown_nonorthogonal_state(seed: int | None = None) -> QuantumState:
    rng = np.random.default_rng(seed)
    theta = float(rng.uniform(0.2, np.pi - 0.2))
    phi = float(rng.uniform(0, 2 * np.pi))
    vec = np.array(
        [np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)],
        dtype=complex,
    )
    return QuantumState("unknown", vec, StateKind.UNKNOWN, "mixed")


def exact_clone(state: QuantumState) -> QuantumState:
    """Exact independent clone is only allowed for known orthogonal computational states."""
    if state.kind == StateKind.UNKNOWN:
        raise NoCloningViolation(
            "No-Cloning Theorem: cannot produce an exact independent copy of an unknown "
            "non-orthogonal quantum state without disturbing the original."
        )
    # Known orthogonal computational basis states can be prepared afresh (not cloned from unknown).
    return QuantumState(state.label, state.vector.copy(), StateKind.COMPUTATIONAL, state.basis)


def linearity_contradiction_demo() -> dict:
    """Classic textbook contradiction: a linear cloner cannot clone both |+> and |0>/|1>."""
    # Ideal clone map would send |ψ>|0> -> |ψ>|ψ>
    # For |0> and |1> that forces |+>|0> -> (|00>+|11>)/√2 ≠ |+>|+>
    target = np.kron(ket_plus().vector, ket_plus().vector)
    forced = (np.kron(ket0().vector, ket0().vector) + np.kron(ket1().vector, ket1().vector)) / np.sqrt(2)
    overlap = float(np.abs(np.vdot(target, forced)) ** 2)
    return {
        "claim": "A unitary that clones |0> and |1> cannot clone |+>",
        "target_state": "|+>|+>",
        "forced_by_linearity": "(|00>+|11>)/√2",
        "fidelity": overlap,
        "exact_clone_possible": False,
        "principle": "Linearity of quantum mechanics forbids a universal exact cloner",
    }


def prepare_bb84(n: int = 32, seed: int | None = None) -> SessionState:
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=n).tolist()
    bases = rng.choice(["Z", "X"], size=n).tolist()
    return SessionState(session_id=f"bb84-{rng.integers(1e9)}", bits=bits, bases=bases, sent=True)


def simulate_clone_attack(session: SessionState, qber_threshold: float = 0.11) -> CloneAttempt:
    """Attacker tries to keep an exact independent copy and forward a photon — must disturb."""
    if not session.sent:
        return CloneAttempt(False, "No transmission in progress")
    # Measure-and-resend in random basis → ~25% QBER when bases later sifted
    rng = np.random.default_rng()
    mismatches = 0
    compared = 0
    for bit, basis in zip(session.bits, session.bases):
        attacker_basis = rng.choice(["Z", "X"])
        if attacker_basis == basis:
            # correct guess: no error introduced
            compared += 1
        else:
            # wrong basis: 50% chance of bit flip after resend
            compared += 1
            if rng.random() < 0.5:
                mismatches += 1
    qber = mismatches / max(compared, 1)
    session.attacked = True
    session.disturbed = True
    session.qber = qber
    alarm = qber >= qber_threshold
    if alarm:
        session.alarms.append(f"QBER {qber:.3f} exceeds threshold {qber_threshold}")
    return CloneAttempt(
        allowed=False,
        reason="Exact independent photon duplication of unknown BB84 states is forbidden; "
        "measure-and-resend disturbs the channel.",
        fidelity=None,
        disturbed=True,
        qber=qber,
        alarm=alarm,
    )


def simulate_delayed_measurement(session: SessionState, qber_threshold: float = 0.11) -> CloneAttempt:
    """Delayed measurement still requires interaction → disturbance + elevated QBER."""
    result = simulate_clone_attack(session, qber_threshold)
    result.reason = (
        "Delayed measurement on a purported copy still requires an interaction with the "
        "unknown state; undisturbed original transmission cannot be preserved."
    )
    return result
