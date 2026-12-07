#!/usr/bin/env bash
set -euo pipefail
OUT_DIR="${1:-$HOME/qclon_audits}"
TS="$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT_DIR"
ss -tulpn > "$OUT_DIR/ports_$TS.txt"
docker ps -a --format '{{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}' > "$OUT_DIR/docker_$TS.txt"
ls -la /opt > "$OUT_DIR/opt_$TS.txt" 2>/dev/null || true
ls -la "$HOME/qclon" > "$OUT_DIR/qclon_home_$TS.txt" 2>/dev/null || echo "no ~/qclon" > "$OUT_DIR/qclon_home_$TS.txt"
echo "Wrote audits to $OUT_DIR (*_$TS.txt)"
