# QClonAudit

Hybrid QPU + CPU backend demonstrating the **No-Cloning Theorem** and **Bernstein–Vazirani**, with GPU-proxy and high-RAM tiers.

Public repo: [BorelSigmaInc/qclon-audit](https://github.com/BorelSigmaInc/qclon-audit)

## Isolation rules (Hetzner)

- Deploy path: `~/qclon` (does not touch `/opt` or existing projects)
- Docker network: `qclon-net` only
- Public API: **`http://46.224.200.113:8443`** (host port `8443` only; Redis stays internal)
- Containers: `qclon-api`, `qclon-redis`
- Memory caps: API 2g, Redis 512m

## Public cloud access

No local GPU/QPU/storage required for clients — call the hosted API:

- **Instruction manual:** http://46.224.200.113:8443/doc
- OpenAPI UI: http://46.224.200.113:8443/docs
- Capabilities catalog: http://46.224.200.113:8443/capabilities
- Health: http://46.224.200.113:8443/health
- Host profile: http://46.224.200.113:8443/infra/host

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

Docs (public): `http://46.224.200.113:8443/docs`

## Hetzner deploy (from this repo)

```bash
# on Hetzner as rrmr
git clone https://github.com/BorelSigmaInc/qclon-audit.git ~/qclon
cd ~/qclon/backend
cp .env.example .env
docker compose up -d --build
curl http://127.0.0.1:8443/health
curl http://46.224.200.113:8443/health
```

## License

Proprietary — BorelSigmaInc.
