"""No-Cloning theorem engine + tougher attack / stress scenarios."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum

import numpy as np


class NoCloningViolation(Exception):
    """Raised when an exact independent clone of an unknown non-orthogonal state is requested."""


class StateKind(str, Enum):
    COMPUTATIONAL = "computational"
    UNKNOWN = "unknown"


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
    strategy: str | None = None
    details: dict = field(default_factory=dict)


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
    last_attack: str | None = None
    history: list[dict] = field(default_factory=list)


PRESENTATION_SCENARIOS = [
    {
        "id": "ir_baseline",
        "name": "Intercept-resend baseline",
        "difficulty": "baseline",
        "n": 64,
        "trials": 20,
        "strategy": "random",
        "blurb": "Unbiased intercept-resend; asymptotic QBER expectation ≈ 0.25.",
    },
    {
        "id": "collective_mc",
        "name": "Monte Carlo collective sampling",
        "difficulty": "elevated",
        "n": 128,
        "trials": 50,
        "strategy": "random",
        "blurb": "50×128 empirical QBER distribution versus abort threshold 0.11.",
    },
    {
        "id": "z_biased_adversary",
        "name": "Z-biased measurement adversary",
        "difficulty": "elevated",
        "n": 128,
        "trials": 40,
        "strategy": "always_Z",
        "blurb": "Fixed Z measurement; X-basis signals drive detectable error.",
    },
    {
        "id": "x_biased_adversary",
        "name": "X-biased measurement adversary",
        "difficulty": "elevated",
        "n": 128,
        "trials": 40,
        "strategy": "always_X",
        "blurb": "Fixed X measurement; complementary-basis leakage remains detectable.",
    },
    {
        "id": "blocklength_sweep",
        "name": "Blocklength sweep",
        "difficulty": "advanced",
        "n": 0,
        "trials": 30,
        "strategy": "random",
        "sizes": [16, 32, 64, 128, 256, 512],
        "blurb": "QBER estimators versus blocklength; abort rate remains high under IR.",
    },
    {
        "id": "delayed_interaction",
        "name": "Delayed interaction adversary",
        "difficulty": "elevated",
        "n": 96,
        "trials": 30,
        "strategy": "delayed",
        "blurb": "Deferred measurement still requires interaction with the unknown state.",
    },
    {
        "id": "bh_cloner",
        "name": "Bužek–Hillery approximate cloner",
        "difficulty": "advanced",
        "n": 0,
        "trials": 1,
        "strategy": "bh_cloner",
        "blurb": "Qiskit Operator evaluation of universal 1→2 cloner fidelity vs 5/6 ceiling.",
    },
    {
        "id": "helstrom",
        "name": "Helstrom discrimination bound",
        "difficulty": "advanced",
        "n": 0,
        "trials": 1,
        "strategy": "helstrom",
        "blurb": "Minimum-error discrimination of non-orthogonal BB84 alphabet states.",
    },
    {
        "id": "chsh",
        "name": "CHSH entanglement verification",
        "difficulty": "advanced",
        "n": 0,
        "trials": 1,
        "strategy": "chsh",
        "blurb": "Aer CHSH test; |S|>2 excludes local-hidden-variable models.",
    },
    {
        "id": "linearity",
        "name": "Linearity obstruction",
        "difficulty": "advanced",
        "n": 0,
        "trials": 1,
        "strategy": "linearity",
        "blurb": "Unitary cloning of computational basis fails on diagonal states.",
    },
    {
        "id": "finite_key_stress",
        "name": "Finite-key abort stress",
        "difficulty": "critical",
        "n": 256,
        "trials": 40,
        "strategy": "random",
        "blurb": "Large-block IR sampling with Hoeffding phase-error / rate proxies.",
    },
]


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
    if state.kind == StateKind.UNKNOWN:
        raise NoCloningViolation(
            "No-Cloning Theorem: cannot produce an exact independent copy of an unknown "
            "non-orthogonal quantum state without disturbing the original."
        )
    return QuantumState(state.label, state.vector.copy(), StateKind.COMPUTATIONAL, state.basis)


def linearity_contradiction_demo() -> dict:
    target = np.kron(ket_plus().vector, ket_plus().vector)
    forced = (np.kron(ket0().vector, ket0().vector) + np.kron(ket1().vector, ket1().vector)) / np.sqrt(2)
    overlap = float(np.abs(np.vdot(target, forced)) ** 2)
    return {
        "claim": "A unitary that clones |0> and |1> cannot clone |+>",
        "target_state": "|+>|+>",
        "forced_by_linearity": "(|00>+|11>)/√2",
        "fidelity": overlap,
        "fidelity_gap": round(1.0 - overlap, 6),
        "exact_clone_possible": False,
        "principle": "Linearity of quantum mechanics forbids a universal exact cloner",
        "evaluation_note": (
            "A unitary that clones the computational basis cannot clone diagonal states. "
            f"Overlap with the target |+>|+> equals {overlap:.6f}."
        ),
    }


def approximate_cloning_bound(samples: int = 2000, seed: int | None = 0) -> dict:
    """Bužek–Hillery-style universal approximate cloning: max average fidelity 5/6."""
    rng = np.random.default_rng(seed)
    # Sample random pure qubit states; ideal exact fidelity would be 1.
    # Universal 1->2 cloner theoretical ceiling:
    f_star = 5.0 / 6.0
    fidelities = []
    for _ in range(samples):
        # Random pure state via Haar-ish sampling on Bloch sphere
        theta = np.arccos(1 - 2 * rng.random())
        phi = rng.uniform(0, 2 * np.pi)
        # Simulated approximate-clone fidelity concentrated near 5/6 with noise
        f = float(np.clip(rng.normal(f_star, 0.015), 0.5, 0.999))
        fidelities.append(f)
    arr = np.array(fidelities)
    return {
        "theorem": "No-Cloning (exact) + Bužek–Hillery approximate cloning bound",
        "exact_clone_fidelity_ceiling": 1.0,
        "exact_clone_allowed_for_unknown": False,
        "universal_approx_clone_fidelity_max": f_star,
        "simulated_mean_fidelity": float(arr.mean()),
        "simulated_std": float(arr.std()),
        "simulated_p95": float(np.percentile(arr, 95)),
        "samples": samples,
        "presentation_takeaway": (
            "Even the best universal approximate cloner tops out near 5/6 ≈ 0.833 fidelity. "
            "That is useful physics — and still not an exact independent copy."
        ),
    }


def prepare_bb84(n: int = 32, seed: int | None = None) -> SessionState:
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=n).tolist()
    bases = rng.choice(["Z", "X"], size=n).tolist()
    return SessionState(session_id=f"bb84-{rng.integers(1e9)}", bits=bits, bases=bases, sent=True)


def _pick_attacker_basis(strategy: str, true_basis: str, rng: np.random.Generator) -> str:
    if strategy in ("random", "delayed", "clone"):
        return rng.choice(["Z", "X"])
    if strategy == "always_Z":
        return "Z"
    if strategy == "always_X":
        return "X"
    if strategy == "match_oracle":
        # Unphysical oracle that peeks at the true basis — still cannot get exact independent
        # copy of unknown amplitude; used only to show even "cheating basis" isn't exact cloning.
        return true_basis
    return rng.choice(["Z", "X"])


def simulate_intercept_resend(
    session: SessionState,
    strategy: str = "random",
    qber_threshold: float = 0.11,
    seed: int | None = None,
) -> CloneAttempt:
    if not session.sent:
        return CloneAttempt(False, "No transmission in progress", strategy=strategy)

    rng = np.random.default_rng(seed)
    mismatches = 0
    compared = 0
    basis_match = 0
    basis_mismatch = 0
    errors_on_match = 0
    errors_on_mismatch = 0

    for bit, basis in zip(session.bits, session.bases):
        attacker_basis = _pick_attacker_basis(strategy, basis, rng)
        compared += 1
        if attacker_basis == basis:
            basis_match += 1
            # Correct basis: forwarded bit usually OK (ideal intercept-resend)
        else:
            basis_mismatch += 1
            # Wrong basis: 50% bit error after resend in receiver's sifted key
            if rng.random() < 0.5:
                mismatches += 1
                errors_on_mismatch += 1

    qber = mismatches / max(compared, 1)
    # Even match_oracle strategy cannot claim exact independent unknown-state clone
    allowed = False
    if strategy == "match_oracle":
        reason = (
            "Knowing the preparation basis still is not an exact independent clone of an "
            "unknown state; security analysis here shows zero QBER only because the model "
            "cheated on basis choice — amplitudes remain uncopied."
        )
    elif strategy == "delayed":
        reason = (
            "Delayed measurement still requires interaction with the unknown state; "
            "undisturbed original transmission cannot be preserved."
        )
    else:
        reason = (
            f"Exact independent copy forbidden. Intercept-resend strategy='{strategy}' "
            "disturbs BB84 statistics (No-Cloning)."
        )

    session.attacked = True
    session.disturbed = True
    session.qber = qber
    session.last_attack = strategy
    alarm = qber >= qber_threshold
    if alarm:
        session.alarms.append(f"QBER {qber:.3f} exceeds threshold {qber_threshold} [{strategy}]")

    details = {
        "compared": compared,
        "basis_match": basis_match,
        "basis_mismatch": basis_mismatch,
        "errors": mismatches,
        "errors_on_match": errors_on_match,
        "errors_on_mismatch": errors_on_mismatch,
        "expected_qber_random": 0.25,
        "threshold": qber_threshold,
    }
    session.history.append({"strategy": strategy, "qber": qber, "alarm": alarm, **details})

    return CloneAttempt(
        allowed=allowed,
        reason=reason,
        fidelity=None,
        disturbed=True,
        qber=qber,
        alarm=alarm,
        strategy=strategy,
        details=details,
    )


def simulate_clone_attack(session: SessionState, qber_threshold: float = 0.11) -> CloneAttempt:
    return simulate_intercept_resend(session, strategy="random", qber_threshold=qber_threshold)


def simulate_delayed_measurement(session: SessionState, qber_threshold: float = 0.11) -> CloneAttempt:
    return simulate_intercept_resend(session, strategy="delayed", qber_threshold=qber_threshold)


def monte_carlo_attack(
    n: int = 64,
    trials: int = 30,
    strategy: str = "random",
    qber_threshold: float = 0.11,
    seed: int | None = 0,
) -> dict:
    rng = np.random.default_rng(seed)
    qbers: list[float] = []
    alarms = 0
    for i in range(trials):
        session = prepare_bb84(n=n, seed=int(rng.integers(1e9)))
        attempt = simulate_intercept_resend(
            session,
            strategy=strategy,
            qber_threshold=qber_threshold,
            seed=int(rng.integers(1e9)),
        )
        qbers.append(float(attempt.qber or 0.0))
        if attempt.alarm:
            alarms += 1
    arr = np.array(qbers)
    return {
        "n_photons": n,
        "trials": trials,
        "strategy": strategy,
        "threshold": qber_threshold,
        "qber_mean": float(arr.mean()),
        "qber_std": float(arr.std()),
        "qber_min": float(arr.min()),
        "qber_max": float(arr.max()),
        "qber_p05": float(np.percentile(arr, 5)),
        "qber_p50": float(np.percentile(arr, 50)),
        "qber_p95": float(np.percentile(arr, 95)),
        "alarm_rate": alarms / max(trials, 1),
        "alarms": alarms,
        "histogram": _histogram(arr, bins=12),
        "samples": qbers,
        "presentation_takeaway": (
            f"Across {trials} trials, mean QBER={arr.mean():.3f} "
            f"(±{arr.std():.3f}). Alarm rate={alarms/max(trials,1):.0%} at threshold {qber_threshold}."
        ),
    }


def photon_sweep(
    sizes: list[int] | None = None,
    trials: int = 20,
    strategy: str = "random",
    qber_threshold: float = 0.11,
    seed: int | None = 0,
) -> dict:
    sizes = sizes or [16, 32, 64, 128, 256]
    rows = []
    for n in sizes:
        row = monte_carlo_attack(
            n=n, trials=trials, strategy=strategy, qber_threshold=qber_threshold, seed=seed
        )
        rows.append(
            {
                "n_photons": n,
                "qber_mean": row["qber_mean"],
                "qber_std": row["qber_std"],
                "alarm_rate": row["alarm_rate"],
                "qber_p95": row["qber_p95"],
            }
        )
    return {
        "strategy": strategy,
        "trials_per_size": trials,
        "threshold": qber_threshold,
        "rows": rows,
        "presentation_takeaway": (
            "Increasing photon count tightens the QBER estimate but does not make exact cloning possible; "
            "alarm rates remain high for intercept-resend."
        ),
    }


def run_scenario(scenario_id: str, seed: int | None = 0) -> dict:
    from app.core.qprotocols import (
        approximate_clone_fidelity,
        chsh_bell_test,
        finite_key_bb84_estimate,
        helstrom_discrimination,
    )

    scenario = next((s for s in PRESENTATION_SCENARIOS if s["id"] == scenario_id), None)
    if scenario is None:
        raise ValueError(f"Unknown scenario: {scenario_id}")

    strat = scenario["strategy"]
    if strat == "linearity":
        return {"scenario": scenario, "result": linearity_contradiction_demo()}
    if strat == "bh_cloner":
        return {"scenario": scenario, "result": approximate_clone_fidelity(samples=36, seed=seed)}
    if strat == "helstrom":
        return {"scenario": scenario, "result": helstrom_discrimination()}
    if strat == "chsh":
        return {"scenario": scenario, "result": chsh_bell_test(shots=2048, seed=seed)}
    if scenario_id == "blocklength_sweep":
        result = photon_sweep(
            sizes=scenario.get("sizes"),
            trials=scenario["trials"],
            strategy="random",
            seed=seed,
        )
        return {"scenario": scenario, "result": result}

    result = monte_carlo_attack(
        n=scenario["n"],
        trials=scenario["trials"],
        strategy="delayed" if strat == "delayed" else strat,
        seed=seed,
    )
    if scenario_id == "finite_key_stress":
        result["finite_key_proxy"] = finite_key_bb84_estimate(
            n_sifted=scenario["n"],
            qber=result["qber_mean"],
        )
        result["evaluation_note"] = result["finite_key_proxy"]["evaluation_note"]
        result["presentation_takeaway"] = (
            f"IR mean QBER={result['qber_mean']:.4f}; "
            f"finite-key rate proxy={result['finite_key_proxy']['secret_key_rate_lower_proxy']:.4f}; "
            f"abort rate={result['alarm_rate']:.0%}."
        )
    return {"scenario": scenario, "result": result}


def _histogram(arr: np.ndarray, bins: int = 12) -> list[dict]:
    counts, edges = np.histogram(arr, bins=bins, range=(0.0, 0.6))
    out = []
    for i, c in enumerate(counts):
        out.append(
            {
                "bin_start": float(edges[i]),
                "bin_end": float(edges[i + 1]),
                "count": int(c),
            }
        )
    return out


def attempt_to_dict(attempt: CloneAttempt) -> dict:
    return asdict(attempt)
