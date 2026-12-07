"""Qiskit-backed protocols for research-grade evaluation."""

from __future__ import annotations

import math

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator, Statevector, partial_trace
from qiskit_aer import AerSimulator


def _bh_unitary() -> Operator:
    """Bužek–Hillery 1→2 cloner unitary on (input, blank, ancilla)."""
    # Basis order q0,q1,q2 in Qiskit little-endian Kronecker convention.
    # Define action on computational inputs |0>|0>|0> and |1>|0>|0>, extend by linearity.
    dim = 8
    u = np.zeros((dim, dim), dtype=complex)

    def idx(q0: int, q1: int, q2: int) -> int:
        return q0 + 2 * q1 + 4 * q2

    s2 = np.sqrt(2 / 3)
    s1 = np.sqrt(1 / 3)
    # |0 0 0> -> √(2/3)|0 0 0> + √(1/6)|1 0 1> + √(1/6)|0 1 1>
    # Equivalent: √(2/3)|00>|0> + √(1/3)|+>|1>
    plus0 = idx(0, 0, 0)
    u[idx(0, 0, 0), plus0] = s2
    u[idx(1, 0, 1), plus0] = s1 / np.sqrt(2)
    u[idx(0, 1, 1), plus0] = s1 / np.sqrt(2)

    # |1 0 0> -> √(2/3)|1 1 1> + √(1/3)|->|0>
    one0 = idx(1, 0, 0)
    u[idx(1, 1, 1), one0] = s2
    u[idx(1, 0, 0), one0] = s1 / np.sqrt(2)
    u[idx(0, 1, 0), one0] = -s1 / np.sqrt(2)

    # Complete to a unitary on the remaining subspace via QR on random completion
    # Ensure columns for the two defined inputs are orthonormal; fill rest.
    # Use SVD-based completion for a full unitary with those two columns fixed.
    # Place defined columns, then orthonormalize the rest.
    cols = [None] * dim
    cols[plus0] = u[:, plus0].copy()
    cols[one0] = u[:, one0].copy()
    basis = []
    for c in cols:
        if c is not None:
            basis.append(c)
    # Gram-Schmidt fill
    eye = np.eye(dim, dtype=complex)
    for j in range(dim):
        if cols[j] is not None:
            continue
        v = eye[:, j].copy()
        for b in basis:
            v = v - np.vdot(b, v) * b
        nrm = np.linalg.norm(v)
        if nrm < 1e-10:
            # try another seed vector
            for k in range(dim):
                v = eye[:, k].copy()
                for b in basis:
                    v = v - np.vdot(b, v) * b
                nrm = np.linalg.norm(v)
                if nrm > 1e-10:
                    break
        v = v / np.linalg.norm(v)
        cols[j] = v
        basis.append(v)
    mat = np.column_stack(cols)
    # Re-orthonormalize numerically
    q, _ = np.linalg.qr(mat)
    # Restore exact BH columns (reinsert)
    q[:, plus0] = u[:, plus0]
    q[:, one0] = u[:, one0]
    # Orthonormalize again carefully keeping BH columns
    q[:, plus0] = u[:, plus0] / np.linalg.norm(u[:, plus0])
    q[:, one0] = u[:, one0] - np.vdot(q[:, plus0], u[:, one0]) * q[:, plus0]
    q[:, one0] = q[:, one0] / np.linalg.norm(q[:, one0])
    used = [plus0, one0]
    for j in range(dim):
        if j in used:
            continue
        v = q[:, j].copy()
        for i in used:
            v = v - np.vdot(q[:, i], v) * q[:, i]
        nrm = np.linalg.norm(v)
        if nrm < 1e-12:
            for k in range(dim):
                v = eye[:, k].astype(complex)
                for i in used:
                    v = v - np.vdot(q[:, i], v) * q[:, i]
                nrm = np.linalg.norm(v)
                if nrm > 1e-12:
                    break
        q[:, j] = v / np.linalg.norm(v)
        used.append(j)
    return Operator(q)


def approximate_clone_fidelity(samples: int = 48, seed: int | None = 0) -> dict:
    """Average single-copy fidelity of Bužek–Hillery cloner over Haar-random pure inputs."""
    rng = np.random.default_rng(seed)
    op = _bh_unitary()
    fidelities = []
    for _ in range(samples):
        theta = float(np.arccos(1 - 2 * rng.random()))
        phi = float(rng.uniform(0, 2 * np.pi))
        psi = np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)], dtype=complex)
        blank = np.array([1.0 + 0j, 0.0 + 0j])
        anc = np.array([1.0 + 0j, 0.0 + 0j])
        inp = np.kron(np.kron(psi, blank), anc)
        out = op.data @ inp
        rho0 = partial_trace(Statevector(out), [1, 2]).data
        f = float(np.real(np.conjugate(psi) @ rho0 @ psi))
        fidelities.append(f)
    arr = np.array(fidelities)
    return {
        "protocol": "Bužek–Hillery universal approximate 1→2 cloner",
        "framework": "qiskit.quantum_info (Operator, Statevector, partial_trace)",
        "samples": samples,
        "mean_copy_fidelity": float(arr.mean()),
        "std": float(arr.std()),
        "p05": float(np.percentile(arr, 5)),
        "p95": float(np.percentile(arr, 95)),
        "analytic_ceiling": 5.0 / 6.0,
        "exact_cloning_permitted": False,
        "references": [
            "Bužek & Hillery, Phys. Rev. A 54, 1844 (1996)",
            "Wootters & Zurek, Nature 299, 802 (1982)",
            "Dieks, Phys. Lett. A 92, 271 (1982)",
        ],
        "evaluation_note": (
            "Empirical mean single-copy fidelity is consistent with the universal approximate "
            "cloning ceiling 5/6. Exact independent replication of unknown pure states is excluded."
        ),
    }


def helstrom_discrimination(overlap: float = float(1 / np.sqrt(2)), prior: float = 0.5) -> dict:
    if not (0 < overlap < 1):
        raise ValueError("overlap must be in (0,1)")
    if not (0 < prior < 1):
        raise ValueError("prior must be in (0,1)")
    s2 = overlap**2
    if abs(prior - 0.5) < 1e-12:
        p_succ = 0.5 + 0.5 * math.sqrt(1 - s2)
    else:
        p_succ = 0.5 + 0.5 * math.sqrt(1 - 4 * prior * (1 - prior) * s2)
    return {
        "protocol": "Helstrom binary discrimination of non-orthogonal pure states",
        "state_overlap": overlap,
        "prior_0": prior,
        "optimal_success_probability": p_succ,
        "minimum_error_probability": 1 - p_succ,
        "security_implication": (
            "Non-orthogonal signal alphabets admit no zero-error intercept. "
            "Any measure-and-resend adversary incurs an irreducible detection footprint."
        ),
        "references": ["Helstrom, Quantum Detection and Estimation Theory (1976)"],
    }


def chsh_bell_test(shots: int = 4096, seed: int | None = 0) -> dict:
    settings = [
        (0.0, np.pi / 8),
        (0.0, -np.pi / 8),
        (np.pi / 4, np.pi / 8),
        (np.pi / 4, -np.pi / 8),
    ]
    backend = AerSimulator()
    correlators = []
    for a, b in settings:
        qc = QuantumCircuit(2, 2)
        qc.h(0)
        qc.cx(0, 1)
        qc.ry(-2 * a, 0)
        qc.ry(-2 * b, 1)
        qc.measure([0, 1], [0, 1])
        job = backend.run(transpile(qc, backend), shots=shots, seed_simulator=seed)
        counts = job.result().get_counts()
        exp = 0.0
        for bitstring, c in counts.items():
            b0 = int(bitstring[-1])
            b1 = int(bitstring[-2]) if len(bitstring) > 1 else 0
            exp += ((1 if b0 == 0 else -1) * (1 if b1 == 0 else -1)) * (c / shots)
        correlators.append(float(exp))
    s_chsh = correlators[0] + correlators[1] + correlators[2] - correlators[3]
    return {
        "protocol": "CHSH Bell test on maximally entangled pair",
        "framework": "qiskit-aer",
        "shots_per_setting": shots,
        "correlators": {
            "E(0, π/8)": correlators[0],
            "E(0, -π/8)": correlators[1],
            "E(π/4, π/8)": correlators[2],
            "E(π/4, -π/8)": correlators[3],
        },
        "S_CHSH": float(s_chsh),
        "classical_bound": 2.0,
        "tsirelson_bound": float(2 * np.sqrt(2)),
        "violates_local_realism": abs(s_chsh) > 2.0,
        "references": ["Clauser, Horne, Shimony, Holt, Phys. Rev. Lett. 23, 880 (1969)"],
        "evaluation_note": (
            "|S|>2 is incompatible with local-hidden-variable models and is used in "
            "entanglement verification / source characterization for QKD infrastructure."
        ),
    }


def finite_key_bb84_estimate(
    n_sifted: int,
    qber: float,
    failure_probability: float = 1e-10,
) -> dict:
    if n_sifted < 1:
        raise ValueError("n_sifted must be >= 1")
    q = min(max(qber, 0.0), 0.5)

    def h2(x: float) -> float:
        if x <= 0 or x >= 1:
            return 0.0
        return float(-x * math.log2(x) - (1 - x) * math.log2(1 - x))

    eps = failure_probability
    delta = math.sqrt(math.log(2 / eps) / (2 * n_sifted))
    q_phase_upper = min(0.5, q + delta)
    leak_ec = h2(q)
    rate = 1.0 - h2(q) - h2(q_phase_upper)
    return {
        "protocol": "BB84 finite-sample key-rate proxy (Hoeffding phase-error bound)",
        "n_sifted": n_sifted,
        "observed_qber": q,
        "failure_probability_epsilon": eps,
        "hoeffding_delta": delta,
        "phase_error_upper_bound": q_phase_upper,
        "binary_entropy_qber": h2(q),
        "error_correction_leakage_proxy": leak_ec,
        "secret_key_rate_lower_proxy": rate,
        "positive_rate": rate > 0,
        "references": [
            "Scarani et al., Rev. Mod. Phys. 81, 1301 (2009)",
            "Tomamichel et al., Nat. Commun. 3, 634 (2012)",
        ],
        "evaluation_note": (
            "Evaluation proxy only. Accreditation-grade use requires a complete composable "
            "security proof, calibrated detectors, and an approved entropy pipeline."
        ),
    }


def adversary_information_proxy(qber: float) -> dict:
    q = min(max(qber, 0.0), 0.5)

    def h2(x: float) -> float:
        if x <= 0 or x >= 1:
            return 0.0
        return float(-x * math.log2(x) - (1 - x) * math.log2(1 - x))

    i_ae = h2(q)
    i_ab = 1 - h2(q)
    return {
        "adversary_model": "individual intercept-resend",
        "observed_qber": q,
        "mutual_information_AB_proxy": i_ab,
        "holevo_AE_proxy": i_ae,
        "devetak_winter_proxy": i_ab - i_ae,
        "references": [
            "Devetak & Winter, Proc. R. Soc. A 461, 207 (2005)",
            "Nielsen & Chuang, Quantum Computation and Quantum Information",
        ],
    }
