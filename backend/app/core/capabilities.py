"""Clear catalog: what is live now vs roadmap."""

from __future__ import annotations

PURPOSE = (
    "QClonAudit proves the No-Cloning Theorem on a live API: "
    "an attacker cannot make an exact independent copy of an unknown quantum state "
    "without disturbing the original transmission. "
    "Bernstein–Vazirani is the flagship quantum demo on the same server."
)

# Only endpoints that work on this Hetzner deployment today.
LIVE_API = [
    {"method": "GET", "path": "/", "use": "Program overview and geometric figures"},
    {"method": "GET", "path": "/demo", "use": "Interactive evaluation console"},
    {"method": "GET", "path": "/doc", "use": "Instruction manual"},
    {"method": "GET", "path": "/openapi", "use": "Human OpenAPI reference page"},
    {"method": "GET", "path": "/docs", "use": "Interactive API tester (Swagger)"},
    {"method": "GET", "path": "/health", "use": "Liveness"},
    {"method": "GET", "path": "/api", "use": "Short map of every live route"},
    {"method": "GET", "path": "/noclone/report/scientific", "use": "Scientific dossier JSON with precise measurements"},
    {"method": "GET", "path": "/noclone/report/scientific.md", "use": "Downloadable Markdown scientific report"},
    {"method": "GET", "path": "/noclone/report/scientific.txt", "use": "Downloadable plain-text scientific report"},
    {"method": "POST", "path": "/noclone/send", "use": "Start a BB84 send session"},
    {"method": "POST", "path": "/noclone/attack/clone", "use": "Try illegal clone → QBER alarm"},
    {"method": "POST", "path": "/noclone/attack/advanced", "use": "Biased / delayed / oracle strategies"},
    {"method": "POST", "path": "/noclone/attack/delay", "use": "Delayed-measurement attack"},
    {"method": "GET", "path": "/noclone/scenarios", "use": "Presentation scenario catalog"},
    {"method": "POST", "path": "/noclone/scenarios/run", "use": "Run hard/expert scenario"},
    {"method": "POST", "path": "/noclone/stress/montecarlo", "use": "Monte Carlo QBER stress test"},
    {"method": "POST", "path": "/noclone/stress/sweep", "use": "Photon-number sweep"},
    {"method": "GET", "path": "/noclone/proof/approx-bound", "use": "Approximate cloning bound ~5/6"},
    {"method": "GET", "path": "/noclone/monitor/{session_id}", "use": "Check QBER / alarm"},
    {"method": "GET", "path": "/noclone/report/{session_id}", "use": "Session evaluation report"},
    {"method": "GET", "path": "/noclone/proof/linearity", "use": "Linearity contradiction proof"},
    {"method": "GET", "path": "/noclone/proof/bh-cloner", "use": "Bužek–Hillery fidelity measurement"},
    {"method": "GET", "path": "/noclone/proof/helstrom", "use": "Helstrom discrimination bound"},
    {"method": "GET", "path": "/noclone/proof/chsh", "use": "CHSH correlator on Aer"},
    {"method": "POST", "path": "/noclone/analysis/finite-key", "use": "Finite-key rate proxy"},
    {"method": "POST", "path": "/noclone/proof/exact-clone", "use": "Orthogonal OK / unknown blocked"},
    {"method": "POST", "path": "/quantum/bv", "use": "Run Bernstein–Vazirani (Aer simulator)"},
    {"method": "POST", "path": "/ram/benchmark", "use": "Allocate & touch RAM on server"},
    {"method": "POST", "path": "/ram/vector-index", "use": "In-RAM vector search demo"},
    {"method": "POST", "path": "/ram/stream-sum", "use": "Chunked streaming RAM demo"},
    {"method": "POST", "path": "/ram/memmap", "use": "Memory-map pattern demo"},
    {"method": "GET", "path": "/infra/host", "use": "Live CPU/RAM of Hetzner host"},
    {"method": "GET", "path": "/infra/redis", "use": "Redis cache status"},
    {"method": "GET", "path": "/infra/process", "use": "API process memory"},
    {"method": "GET", "path": "/gpu/status", "use": "GPU proxy status (optional)"},
    {"method": "GET", "path": "/capabilities", "use": "Full live + roadmap catalog"},
]

DEPENDENCIES = [
    {"name": "fastapi + uvicorn", "why": "HTTP API server", "required": True},
    {"name": "pydantic", "why": "Request validation", "required": True},
    {"name": "numpy", "why": "Math + RAM workloads", "required": True},
    {"name": "qiskit + qiskit-aer", "why": "Bernstein–Vazirani simulator", "required": True},
    {"name": "redis", "why": "Shared sessions + cache", "required": True},
    {"name": "httpx", "why": "Optional GPU proxy", "required": True},
    {"name": "Docker Compose", "why": "Isolated Hetzner deploy", "required": True},
    {"name": "Vast.ai GPU_ENDPOINT", "why": "Remote GPU/ML tier", "required": False},
    {"name": "IBM Quantum token", "why": "Real QPU (≤3 min budget)", "required": False},
]

ROADMAP_QPU = [
    "Deutsch-Jozsa", "Grover", "QFT", "Phase estimation", "VQE", "QAOA",
    "Teleportation", "Superdense coding", "E91", "Bell/GHZ", "CHSH", "QRNG",
    "Tomography", "Randomized benchmarking", "ZNE", "Readout mitigation",
    "Transpiler/routing", "Pauli twirling", "Dynamical decoupling", "Pulse control",
    "Quantum kernels", "Amplitude estimation", "Hamiltonian simulation",
    "Quantum walks", "QSVM",
]

ROADMAP_GPU = [
    "PyTorch", "DDP", "AMP", "Flash-attn", "LoRA/QLoRA", "INT8/INT4", "ONNX",
    "TensorRT", "vLLM", "Triton", "DeepSpeed", "FSDP", "torch.compile",
    "RAG", "FAISS", "Ray Tune", "MLflow",
]

ROADMAP_RAM = [
    "Pandas/Polars", "Dask", "Ray", "Spark", "Arrow/Parquet", "DuckDB",
    "Celery workers", "Kafka/NATS", "Postgres feature store",
]

HOST = {
    "public_base": "http://46.224.200.113:8443",
    "cpu": "AMD EPYC-Genoa · 16 vCPU",
    "ram_gb": 30,
    "qclon_api_gb": 6,
    "qclon_redis_gb": 4,
}


def full_catalog() -> dict:
    return {
        "purpose": PURPOSE,
        "host": HOST,
        "live_api": LIVE_API,
        "dependencies": DEPENDENCIES,
        "roadmap": {
            "qpu": ROADMAP_QPU,
            "gpu": ROADMAP_GPU,
            "ram": ROADMAP_RAM,
            "note": "Roadmap items are planned, not callable yet.",
        },
        "workflows": {
            "no_cloning": [
                "POST /noclone/send",
                "POST /noclone/attack/clone",
                "GET /noclone/monitor/{session_id}",
                "GET /noclone/report/{session_id}",
            ],
            "bernstein_vazirani": ["POST /quantum/bv"],
            "server_ram": ["POST /ram/benchmark", "GET /infra/host"],
        },
    }
