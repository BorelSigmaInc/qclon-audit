#!/usr/bin/env bash
# Non-destructive Hetzner deploy for QClonAudit.
# - Uses ~/qclon only
# - Publishes 127.0.0.1:8443 only
# - Writes before/after audits under ~/qclon_audits/
set -euo pipefail

REPO_SSH="${REPO_SSH:-git@github.com:BorelSigmaInc/qclon-audit.git}"
APP_DIR="${APP_DIR:-$HOME/qclon}"
AUDIT_DIR="${AUDIT_DIR:-$HOME/qclon_audits}"
TS="$(date +%Y%m%d_%H%M%S)"

mkdir -p "$AUDIT_DIR"
ss -tulpn > "$AUDIT_DIR/ports_before_$TS.txt"
docker ps -a --format '{{.Names}}\t{{.Ports}}\t{{.Status}}' > "$AUDIT_DIR/docker_before_$TS.txt"
ls -la /opt > "$AUDIT_DIR/opt_before_$TS.txt" 2>/dev/null || true

if ss -tulpn | grep -E ':8443\b' | grep -vq qclon; then
  # Allow re-deploy of our own stack; abort only if another process owns 8443.
  if ! docker ps --format '{{.Names}} {{.Ports}}' | grep -q 'qclon-api.*8443'; then
    echo "ERROR: port 8443 already in use by a non-qclon process — aborting"
    ss -tulpn | grep 8443 || true
    exit 1
  fi
fi

if [[ -d "$APP_DIR/.git" ]]; then
  git -C "$APP_DIR" fetch --all
  git -C "$APP_DIR" pull --ff-only
else
  git clone "$REPO_SSH" "$APP_DIR"
fi

cd "$APP_DIR/backend"
[[ -f .env ]] || cp .env.example .env
docker compose up -d --build

ss -tulpn > "$AUDIT_DIR/ports_after_$TS.txt"
docker ps -a --format '{{.Names}}\t{{.Ports}}\t{{.Status}}' > "$AUDIT_DIR/docker_after_$TS.txt"

echo "=== NEW PORT DIFF (expect only 127.0.0.1:8443) ==="
comm -13 \
  <(awk '{print $5}' "$AUDIT_DIR/ports_before_$TS.txt" | sort -u) \
  <(awk '{print $5}' "$AUDIT_DIR/ports_after_$TS.txt" | sort -u) || true

echo "=== HEALTH ==="
curl -fsS http://127.0.0.1:8443/health
echo
echo "Audits saved in $AUDIT_DIR"
