# QClonAudit

Research evaluation API for the no-cloning theorem, approximate cloning fidelity, Helstrom discrimination, CHSH tests, finite-key proxies, and Bernstein–Vazirani recovery.

**Program:** http://46.224.200.113:8443/  
**Evaluation:** http://46.224.200.113:8443/demo  
**Manual:** http://46.224.200.113:8443/doc  
**OpenAPI page:** http://46.224.200.113:8443/openapi  
**Swagger:** http://46.224.200.113:8443/docs  
**Scientific report (Markdown):** http://46.224.200.113:8443/noclone/report/scientific.md?seed=11  
**Scientific report (JSON):** http://46.224.200.113:8443/noclone/report/scientific?seed=11  
**Route map:** http://46.224.200.113:8443/api

## What it measures

1. Intercept-resend QBER distribution versus abort threshold  
2. Bužek–Hillery mean copy fidelity versus ceiling 5/6  
3. Helstrom optimal success / error probabilities  
4. CHSH correlator S versus classical and Tsirelson bounds  
5. Bernstein–Vazirani hidden-string recovery on Aer  
6. Finite-key rate proxies from observed QBER  

Marking: `RESEARCH EVALUATION ARTIFACT — NOT AN OPERATIONAL ACCREDITATION`

## Download scientific report

```bash
BASE=http://46.224.200.113:8443
curl -fsSL "$BASE/noclone/report/scientific.md?seed=11" -o QClonAudit_report.md
curl -fsS "$BASE/noclone/report/scientific?seed=11" | jq '.facts, .measurements'
```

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
