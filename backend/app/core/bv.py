"""Bernstein–Vazirani algorithm (Aer simulator by default)."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


@dataclass
class BVResult:
    secret: str
    measured: str
    counts: dict[str, int]
    backend: str
    shots: int
    success: bool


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


def run_bv(secret: str = "1011", shots: int = 1024) -> BVResult:
    qc = bernstein_vazirani_circuit(secret)
    backend = AerSimulator()
    job = backend.run(transpile(qc, backend), shots=shots)
    counts = {k: int(v) for k, v in job.result().get_counts().items()}
    measured = max(counts, key=counts.get)
    return BVResult(
        secret=secret,
        measured=measured,
        counts=counts,
        backend="aer_simulator",
        shots=shots,
        success=measured == secret,
    )
