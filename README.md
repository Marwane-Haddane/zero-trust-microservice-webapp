# Zero Trust Microservice Webapp

A university cybersecurity lab for a fictional bank. The application uses
FastAPI services for authentication, accounts, and payments, PostgreSQL
for the ledger, and Nginx for the HTTPS gateway and frontend.

## Run locally

Requires Docker Engine, Docker Compose, and OpenSSL.

```bash
./scripts/setup-lab.sh
docker compose config --quiet
docker compose up --build -d --wait
curl --cacert secrets/ca.crt --resolve bank.lab.test:8443:127.0.0.1 https://bank.lab.test:8443/
```

Use your normal authorized Docker workflow. For the browser, see the [setup
guide](docs/setup.md) for the lab hostname, CA trust, and optional Windows
SSH tunnel. The gateway defaults to loopback. Demo credentials and private
keys are generated locally and ignored by Git.

## Project guide

| Topic | Where to look |
| --- | --- |
| Architecture and request flows | [Architecture](docs/architecture.md) |
| API code and shared image | [Services](services/) |
| Database roles and tables | [Migrations](migrations/) |
| Nginx and Docker | [Gateway](nginx/nginx.conf), [Compose](compose.yaml) |
| Setup issues, evidence, and remediation | [Setup troubleshooting](docs/troubleshooting.md), [Security controls](docs/security-controls.md), [Demonstrations](docs/demonstrations.md) |
| Test and deployment evidence | [Verification](docs/verification.md) |
| Monitoring, YARA and DevSecOps | [Secured lab guide](secured%20mini%20bank/docs/yara-elastic.md), [Elastic Compose overlay](secured%20mini%20bank/compose.siem.yaml) |
| French report outline | [Report notes](docs/report-notes.md) |

The current deployment target is Docker Compose. A future Kubernetes deployment
can live under `k8s/`, with gateway-only ingress, isolated service networking,
resource limits, and a separate migration job. Kubernetes manifests are planned.
