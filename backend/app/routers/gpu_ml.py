from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.config import settings

router = APIRouter(prefix="/gpu", tags=["gpu"])


class ProxyRequest(BaseModel):
    path: str = "/health"
    method: str = "GET"


@router.get("/skills")
def list_gpu_skills() -> dict:
    return {
        "tier": "GPU/ML",
        "count": 30,
        "skills": [
            "PyTorch training",
            "DDP",
            "AMP/bf16",
            "Grad checkpointing",
            "Flash-attn",
            "LoRA",
            "QLoRA",
            "INT8/INT4",
            "ONNX",
            "TensorRT",
            "vLLM",
            "Triton kernels",
            "CUDA streams",
            "cuBLAS",
            "cuDNN",
            "NCCL",
            "DeepSpeed ZeRO",
            "FSDP",
            "torch.compile",
            "Graph opt",
            "Batched inference",
            "KV-cache",
            "Speculative decoding",
            "RAG",
            "FAISS",
            "Embeddings",
            "Eval harness",
            "Ray Tune",
            "MLflow",
            "Prompt pipeline",
        ],
        "endpoint_configured": bool(settings.gpu_endpoint),
        "note": "GPU work is proxied to Vast.ai when GPU_ENDPOINT is set.",
    }


@router.get("/status")
async def gpu_status() -> dict:
    if not settings.gpu_endpoint:
        return {
            "configured": False,
            "status": "not_configured",
            "message": "Set GPU_ENDPOINT to a Vast.ai service URL to enable the GPU tier.",
        }
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{settings.gpu_endpoint.rstrip('/')}/health")
            return {
                "configured": True,
                "status": "up" if resp.status_code == 200 else "degraded",
                "upstream_status": resp.status_code,
                "body": resp.text[:500],
            }
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"GPU endpoint unreachable: {exc}") from exc
