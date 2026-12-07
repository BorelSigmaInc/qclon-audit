"""Bernstein–Vazirani algorithm (Aer) with optional noise for tougher demos."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error


@dataclass
class BVResult:
    secret: str
    measured: str
    counts: dict[str, int]
    backend: str
    shots: int
    success: bool
    noise: dict | None = None
    success_probability: float | None = None


def bernstein_vazirani_circuit(secret: str) -> QuantumCircuit:
    if not secret or any(c not in "01" for c in secret):
        raise ValueError("secret must be a non-empty bitstring of 0/1")
    n = len(secret)
    qc = QuantumCircuit(n + 1, n)
    qc.x(n)
    qc.h(range(n + 1))
    for i, bit in enumerate(reversed(secret)):
        if bit == "1":
            qc.cx(i, n)
    qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def run_bv(
    secret: str = "1011",
    shots: int = 1024,
    noise_level: float = 0.0,
) -> BVResult:
    if noise_level < 0 or noise_level > 0.3:
        raise ValueError("noise_level must be between 0 and 0.3")

    qc = bernstein_vazirani_circuit(secret)
    noise_meta = None
    if noise_level > 0:
        model = NoiseModel()
        model.add_all_qubit_quantum_error(depolarizing_error(noise_level, 1), ["h", "x"])
        model.add_all_qubit_quantum_error(depolarizing_error(min(noise_level * 1.5, 0.4), 2), ["cx"])
        backend = AerSimulator(noise_model=model)
        noise_meta = {
            "depolarizing_1q": noise_level,
            "depolarizing_2q": min(noise_level * 1.5, 0.4),
            "note": "Tougher presentation mode — not ideal Aer",
        }
    else:
        backend = AerSimulator()

    job = backend.run(transpile(qc, backend), shots=shots)
    counts = {k: int(v) for k, v in job.result().get_counts().items()}
    measured = max(counts, key=counts.get)
    success_prob = counts.get(secret, 0) / max(shots, 1)
    return BVResult(
        secret=secret,
        measured=measured,
        counts=counts,
        backend="aer_simulator_noisy" if noise_level > 0 else "aer_simulator",
        shots=shots,
        success=measured == secret,
        noise=noise_meta,
        success_probability=success_prob,
    )
