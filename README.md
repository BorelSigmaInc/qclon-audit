# QClonAudit

Cloud API that proves the **No-Cloning Theorem** and runs **Bernstein–Vazirani**.

**Landing:** http://46.224.200.113:8443/  
**Live demo:** http://46.224.200.113:8443/demo  
**Instruction manual:** http://46.224.200.113:8443/doc  
**Try API:** http://46.224.200.113:8443/docs  
**Route map:** http://46.224.200.113:8443/api

## What it does

1. Start a BB84 send session  
2. Attempt an illegal exact clone → disturbance + QBER alarm  
3. Read monitor / report  
4. Optionally run Bernstein–Vazirani on the server simulator  

Clients need no local GPU, QPU, or heavy storage.

## Deploy (Hetzner)

```bash
git clone https://github.com/BorelSigmaInc/qclon-audit.git ~/qclon
cd ~/qclon/backend
cp .env.example .env
docker compose up -d --build
```

- Public port: **8443** only  
- Path: `~/qclon` (does not touch other services)  
- Caps: API 6 GB · Redis 4 GB on the 30 GB host  

## Repo

https://github.com/BorelSigmaInc/qclon-audit
