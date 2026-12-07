"""Full capability + dependency catalog for QClonAudit."""

from __future__ import annotations

QPU_SKILLS: list[dict] = [
    {"id": "bv", "name": "Bernstein-Vazirani", "status": "live", "endpoint": "POST /quantum/bv"},
    {"id": "dj", "name": "Deutsch-Jozsa", "status": "catalog", "endpoint": None},
    {"id": "grover", "name": "Grover search", "status": "catalog", "endpoint": None},
    {"id": "qft", "name": "Quantum Fourier Transform", "status": "catalog", "endpoint": None},
    {"id": "pe", "name": "Phase estimation", "status": "catalog", "endpoint": None},
    {"id": "vqe", "name": "VQE", "status": "catalog", "endpoint": None},
    {"id": "qaoa", "name": "QAOA", "status": "catalog", "endpoint": None},
    {"id": "teleport", "name": "Quantum teleportation", "status": "catalog", "endpoint": None},
    {"id": "superdense", "name": "Superdense coding", "status": "catalog", "endpoint": None},
    {"id": "bb84", "name": "BB84 QKD", "status": "live", "endpoint": "POST /noclone/send"},
    {"id": "e91", "name": "E91 QKD", "status": "catalog", "endpoint": None},
    {"id": "noclone", "name": "No-Cloning demo", "status": "live", "endpoint": "POST /noclone/attack/clone"},
    {"id": "bell", "name": "Bell state preparation", "status": "catalog", "endpoint": None},
    {"id": "ghz", "name": "GHZ preparation", "status": "catalog", "endpoint": None},
    {"id": "chsh", "name": "CHSH inequality", "status": "catalog", "endpoint": None},
    {"id": "qrng", "name": "Quantum RNG", "status": "catalog", "endpoint": None},
    {"id": "tomography", "name": "State tomography", "status": "catalog", "endpoint": None},
    {"id": "rb", "name": "Randomized benchmarking", "status": "catalog", "endpoint": None},
    {"id": "zne", "name": "Zero-noise extrapolation", "status": "catalog", "endpoint": None},
    {"id": "rem", "name": "Readout error mitigation", "status": "catalog", "endpoint": None},
    {"id": "transpile", "name": "Transpiler levels", "status": "catalog", "endpoint": None},
    {"id": "routing", "name": "Qubit routing", "status": "catalog", "endpoint": None},
    {"id": "twirl", "name": "Pauli twirling", "status": "catalog", "endpoint": None},
    {"id": "dd", "name": "Dynamical decoupling", "status": "catalog", "endpoint": None},
    {"id": "pulse", "name": "Pulse-level control", "status": "catalog", "endpoint": None},
    {"id": "qkernel", "name": "Quantum kernels", "status": "catalog", "endpoint": None},
    {"id": "ae", "name": "Amplitude estimation", "status": "catalog", "endpoint": None},
    {"id": "hamsim", "name": "Hamiltonian simulation", "status": "catalog", "endpoint": None},
    {"id": "qwalk", "name": "Quantum walks", "status": "catalog", "endpoint": None},
    {"id": "qsvm", "name": "QSVM", "status": "catalog", "endpoint": None},
]

GPU_SKILLS: list[dict] = [
    {"id": s, "name": n, "status": "proxy", "endpoint": "GET /gpu/status"}
    for s, n in [
        ("torch", "PyTorch training"),
        ("ddp", "Distributed DataParallel"),
        ("amp", "Mixed precision AMP/bf16"),
        ("ckpt", "Gradient checkpointing"),
        ("flash", "Flash attention"),
        ("lora", "LoRA fine-tuning"),
        ("qlora", "QLoRA"),
        ("int8", "INT8/INT4 quantization"),
        ("onnx", "ONNX export"),
        ("tensorrt", "TensorRT"),
        ("vllm", "vLLM inference"),
        ("triton", "Triton kernels"),
        ("streams", "CUDA streams"),
        ("cublas", "cuBLAS"),
        ("cudnn", "cuDNN"),
        ("nccl", "NCCL"),
        ("deepspeed", "DeepSpeed ZeRO"),
        ("fsdp", "FSDP"),
        ("compile", "torch.compile"),
        ("graph", "Graph optimization"),
        ("batch", "Batched inference"),
        ("kv", "KV cache"),
        ("spec", "Speculative decoding"),
        ("rag", "RAG pipelines"),
        ("faiss", "FAISS vectors"),
        ("embed", "Embedding models"),
        ("eval", "Evaluation harness"),
        ("ray", "Ray Tune"),
        ("mlflow", "MLflow tracking"),
        ("prompt", "Prompt pipelines"),
    ]
]

RAM_SKILLS: list[dict] = [
    {"id": "redis", "name": "Redis LRU cache", "status": "live", "endpoint": "GET /infra/redis"},
    {"id": "numpy_bulk", "name": "NumPy bulk arrays", "status": "live", "endpoint": "POST /ram/benchmark"},
    {"id": "vector_ram", "name": "In-RAM vector index", "status": "live", "endpoint": "POST /ram/vector-index"},
    {"id": "chunk", "name": "Chunked streams", "status": "live", "endpoint": "POST /ram/stream-sum"},
    {"id": "lru", "name": "Process LRU cache", "status": "live", "endpoint": "GET /infra/process"},
    {"id": "memmap", "name": "Memory-map demo", "status": "live", "endpoint": "POST /ram/memmap"},
    {"id": "backpressure", "name": "Allocation backpressure", "status": "live", "endpoint": "POST /ram/benchmark"},
    {"id": "host_profile", "name": "Host RAM/CPU profile", "status": "live", "endpoint": "GET /infra/host"},
    {"id": "pandas", "name": "Pandas large frames", "status": "catalog", "endpoint": None},
    {"id": "polars", "name": "Polars", "status": "catalog", "endpoint": None},
    {"id": "dask", "name": "Dask", "status": "catalog", "endpoint": None},
    {"id": "ray_ram", "name": "Ray object store", "status": "catalog", "endpoint": None},
    {"id": "spark", "name": "Local Spark", "status": "catalog", "endpoint": None},
    {"id": "arrow", "name": "Arrow/Parquet", "status": "catalog", "endpoint": None},
    {"id": "duckdb", "name": "DuckDB", "status": "catalog", "endpoint": None},
    {"id": "llm_ctx", "name": "LLM context management", "status": "catalog", "endpoint": None},
    {"id": "feature", "name": "Feature store", "status": "catalog", "endpoint": None},
    {"id": "prefetch", "name": "Prefetch pipelines", "status": "catalog", "endpoint": None},
    {"id": "zerocopy", "name": "Zero-copy buffers", "status": "catalog", "endpoint": None},
    {"id": "tracemalloc", "name": "tracemalloc", "status": "live", "endpoint": "GET /infra/process"},
    {"id": "memprof", "name": "memory_profiler hooks", "status": "catalog", "endpoint": None},
    {"id": "json_stream", "name": "Streaming JSON", "status": "catalog", "endpoint": None},
    {"id": "nats", "name": "NATS/RabbitMQ", "status": "catalog", "endpoint": None},
    {"id": "postgres", "name": "Postgres tuned", "status": "catalog", "endpoint": None},
    {"id": "sqlite_mem", "name": "SQLite in-memory", "status": "catalog", "endpoint": None},
    {"id": "kafka", "name": "Kafka", "status": "catalog", "endpoint": None},
    {"id": "obj_cache", "name": "Object-store cache", "status": "catalog", "endpoint": None},
    {"id": "edge", "name": "Edge cache", "status": "catalog", "endpoint": None},
    {"id": "celery", "name": "Celery workers", "status": "catalog", "endpoint": None},
    {"id": "uvicorn_w", "name": "Uvicorn multi-worker", "status": "live", "endpoint": "GET /infra/host"},
]

DEPENDENCIES: list[dict] = [
    {"name": "fastapi", "role": "HTTP API framework", "required": True},
    {"name": "uvicorn", "role": "ASGI server", "required": True},
    {"name": "pydantic", "role": "Request/response schemas", "required": True},
    {"name": "numpy", "role": "Linear algebra / RAM workloads", "required": True},
    {"name": "qiskit", "role": "Quantum circuits (BV)", "required": True},
    {"name": "qiskit-aer", "role": "Local QPU simulator", "required": True},
    {"name": "redis", "role": "Shared cache / session fabric", "required": True},
    {"name": "httpx", "role": "GPU endpoint proxy client", "required": True},
    {"name": "docker / compose", "role": "Isolated Hetzner runtime", "required": True},
    {"name": "Vast.ai GPU endpoint", "role": "Optional GPU/ML tier", "required": False},
    {"name": "IBM Quantum token", "role": "Optional hardware QPU (≤3 min)", "required": False},
]

HOST_DESIGN = {
    "target_host": "Hetzner q-dit-main",
    "public_api": "http://46.224.200.113:8443",
    "cpu": {"model": "AMD EPYC-Genoa", "vcpus": 16},
    "memory_gb": 30,
    "disk_gb": 601,
    "qclon_allocation": {
        "api_mem_limit_gb": 6,
        "redis_mem_limit_gb": 4,
        "api_cpus": 4.0,
        "rationale": (
            "Dedicated qclon caps leave headroom for co-tenant services on the same "
            "30 GB host while still exercising multi-GB RAM and multi-core CPU paths."
        ),
    },
}


def full_catalog() -> dict:
    return {
        "program": "QClonAudit",
        "purpose": (
            "Prove and operationalize the No-Cloning Theorem in a live BB84-style audit, "
            "with Bernstein–Vazirani as the flagship QPU demo, plus GPU-proxy and high-RAM tiers."
        ),
        "host": HOST_DESIGN,
        "tiers": {
            "qpu": {"count": len(QPU_SKILLS), "skills": QPU_SKILLS},
            "gpu": {"count": len(GPU_SKILLS), "skills": GPU_SKILLS},
            "ram": {"count": len(RAM_SKILLS), "skills": RAM_SKILLS},
        },
        "dependencies": DEPENDENCIES,
        "live_endpoints": [
            "GET /doc",
            "GET /docs",
            "GET /health",
            "GET /capabilities",
            "GET /infra/host",
            "GET /infra/redis",
            "GET /infra/process",
            "POST /quantum/bv",
            "POST /noclone/send",
            "POST /noclone/attack/clone",
            "POST /noclone/attack/delay",
            "GET /noclone/monitor/{session_id}",
            "GET /noclone/report/{session_id}",
            "POST /ram/benchmark",
            "POST /ram/vector-index",
            "POST /ram/stream-sum",
            "POST /ram/memmap",
            "GET /gpu/status",
        ],
    }
