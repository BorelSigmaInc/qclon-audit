"""Host / process resource introspection for the 30 GB Hetzner profile."""

from __future__ import annotations

import os
import platform
import resource
import time
from functools import lru_cache


def _read_meminfo() -> dict[str, int]:
    out: dict[str, int] = {}
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                parts = line.split()
                if len(parts) >= 2 and parts[0].endswith(":"):
                    out[parts[0][:-1]] = int(parts[1])  # kB
    except OSError:
        pass
    return out


def _read_loadavg() -> list[float]:
    try:
        return list(os.getloadavg())
    except OSError:
        return [0.0, 0.0, 0.0]


def _cpu_count() -> int:
    return os.cpu_count() or 1


def process_snapshot() -> dict:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return {
        "pid": os.getpid(),
        "ru_maxrss_kb": usage.ru_maxrss,
        "ru_utime_s": usage.ru_utime,
        "ru_stime_s": usage.ru_stime,
        "platform": platform.platform(),
        "python": platform.python_version(),
    }


@lru_cache(maxsize=1)
def _boot_id() -> str:
    try:
        with open("/proc/sys/kernel/random/boot_id", encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return "unknown"


def host_snapshot() -> dict:
    mem = _read_meminfo()
    total_kb = mem.get("MemTotal", 0)
    avail_kb = mem.get("MemAvailable", 0)
    free_kb = mem.get("MemFree", 0)
    return {
        "hostname": platform.node(),
        "boot_id": _boot_id(),
        "cpu": {
            "logical_cpus": _cpu_count(),
            "loadavg": _read_loadavg(),
        },
        "memory": {
            "total_gb": round(total_kb / 1024 / 1024, 2),
            "available_gb": round(avail_kb / 1024 / 1024, 2),
            "free_gb": round(free_kb / 1024 / 1024, 2),
            "buffers_kb": mem.get("Buffers", 0),
            "cached_kb": mem.get("Cached", 0),
        },
        "process": process_snapshot(),
        "timestamp": time.time(),
        "design_target_gb": 30,
    }
