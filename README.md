# QClonAudit

Hybrid QPU + CPU backend demonstrating the **No-Cloning Theorem** and **Bernstein–Vazirani**, with GPU-proxy and high-RAM tiers.

Public repo: [BorelSigmaInc/qclon-audit](https://github.com/BorelSigmaInc/qclon-audit)

## Isolation rules (Hetzner)

- Deploy path: `~/qclon` (does not touch `/opt` or existing projects)
- Docker network: `qclon-net` only
- Host bind: **`127.0.0.1:8443` only** (loopback)
- Containers: `qclon-api`, `qclon-redis`
- Memory caps: API 2g, Redis 512m

## Quick start (local Docker)

```bash
cd backend
cp .env.example .env
docker compose up -d --build
curl http://127.0.0.1:8443/health
```

## API surface

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Liveness |
| POST | `/quantum/bv` | Bernstein–Vazirani (Aer) |
| POST | `/noclone/send` | BB84 send session |
| POST | `/noclone/attack/clone` | Clone attack (must disturb) |
| POST | `/noclone/attack/delay` | Delayed-measurement attack |
| GET | `/noclone/monitor/{id}` | QBER monitor |
| GET | `/noclone/report/{id}` | Layman + technical report |

Docs: `http://127.0.0.1:8443/docs`

## Hetzner deploy (from this repo)

```bash
# on Hetzner as rrmr
git clone git@github.com:BorelSigmaInc/qclon-audit.git ~/qclon
cd ~/qclon/backend
cp .env.example .env
docker compose up -d --build
curl http://127.0.0.1:8443/health
```

## License

Proprietary — BorelSigmaInc.
