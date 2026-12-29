<div align="center">

# MiniBank | Zero Trust Microservices

**A hands-on cybersecurity engineering lab for secure banking, defense in depth, DevSecOps and SIEM observability.**

[![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Nginx](https://img.shields.io/badge/Nginx-009639?style=flat-square&logo=nginx&logoColor=white)](https://nginx.org/)
[![Elastic](https://img.shields.io/badge/Elastic-SIEM-005571?style=flat-square&logo=elastic&logoColor=white)](https://www.elastic.co/)

[Architecture](#architecture) · [Quick start](#quick-start) · [Security controls](#security-controls) · [DevSecOps](#devsecops-and-siem) · [Results](#experimental-results) · [Technical report](#technical-report)

**Marwane Haddane** · ENSA Fès · GDNC / Cybersecurity Engineering · 2026–2027

</div>

> [!IMPORTANT]
> MiniBank is an educational prototype using fictitious accounts and data. The deliberately insecure baseline is included for controlled comparison only. Keep the environment isolated, retain loopback bindings, and never expose it or its unauthenticated classroom SIEM to the Internet. This is not production banking software.

## Overview

MiniBank investigates a practical question: **how can a banking microservice architecture verify trust at each boundary, constrain privileges and make security controls observable?**

The project compares two independent implementations of the same core banking functions (login, account balances, transfers and transaction history), with separate PostgreSQL data stores and a shared monitoring platform. The hardened implementation applies defense in depth rather than trusting network location alone.

| Scope | Implementation |
|---|---|
| Application security | Signed JWTs, service authorization, resource ownership, protected browser sessions, transaction invariants |
| Infrastructure | Nginx, TLS, Docker Compose, segmented internal networks, non-root service containers |
| Data security | PostgreSQL service-specific roles, parameterized queries, atomic transfers in integer cents |
| Observability | Structured audit events, Elasticsearch, Kibana and a custom threshold alert watcher |
| DevSecOps | pytest, Bandit, pip-audit, Ruff, mypy and YARA |

## Architecture

![Overall MiniBank architecture: separate hardened and baseline stacks, shared SIEM and DevSecOps results](docs/media/architecture.webp)

The environment consists of three independently managed Compose projects in an Ubuntu virtual machine:

| Component | Repository directory | Purpose |
|---|---|---|
| Hardened bank | [secured mini bank](secured%20mini%20bank/) | Zero Trust-inspired banking application |
| Reference baseline | [vulnerable mini bank](vulnerable%20mini%20bank/) | Educational security comparison |
| Shared monitoring | [siem](siem/) | Elasticsearch, Kibana and alert watcher |

The gateway routes requests to dedicated FastAPI authentication, accounts and payments services. Business data stays behind the gateway. The monitoring overlay forwards structured audit events to the shared SIEM.

![Animated overview of the hardened request lifecycle](docs/media/zero-trust-flow.gif)

*Illustrative animation of the request path; not a screen recording.*

## Quick start

The following path starts the **hardened** application on your own disposable Ubuntu lab VM.

### 1. Prerequisites

- Git, OpenSSL, Docker Engine and Docker Compose v2.
- A local Ubuntu/Linux workstation or VM with Docker access.
- Adequate RAM and disk for container images and PostgreSQL; allocate additional resources if enabling Elastic monitoring.

Check your tools:

```bash
git --version
openssl version
docker --version
docker compose version
```

### 2. Clone and initialize

```bash
git clone https://github.com/Marwane-Haddane/zero-trust-microservice-webapp.git
cd zero-trust-microservice-webapp
cd "secured mini bank"
bash scripts/setup-lab.sh
docker compose config --quiet
docker compose up --build -d --wait
docker compose ps
```

The setup script creates local lab credentials, signing keys and a lab CA/certificate. Keep the generated `secrets/` directory private; **never commit or share it**.

### 3. Open the application

On the same lab VM, add this local hostname mapping to `/etc/hosts` if it is not already present:

```text
127.0.0.1 bank.lab.test
```

Open **https://bank.lab.test:8443** in a browser on the VM. The certificate is issued by the locally generated lab CA. Trust that CA only in the disposable lab browser or VM, or use an explicit CA file when checking TLS; do not disable certificate validation.

To verify HTTPS with the generated CA:

```bash
curl --cacert secrets/ca.crt https://bank.lab.test:8443/
```

Use the local demo accounts described in the secured application's [README](secured%20mini%20bank/README.md). Keep passwords private.

### 4. Enable shared SIEM monitoring (optional)

From the repository root, start the monitoring project, then attach the hardened stack:

```bash
(cd siem && bash scripts/start-siem.sh)
cd "secured mini bank"
docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml up --build -d --wait
docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml ps
```

| Local interface | Address |
|---|---|
| Hardened banking application | https://bank.lab.test:8443 |
| Kibana (monitoring enabled) | http://127.0.0.1:5601 |

Keep the monitoring service bound to the isolated lab host. Consult the [SIEM documentation](siem/README.md) for its configuration and dashboard details.

### 5. Stop the lab

From the secured bank directory:

```bash
docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml down
```

If you started the SIEM, stop it separately from the repository root:

```bash
(cd siem && docker compose down)
```

Do not add `-v` unless you intend to remove persistent lab data.

## Security controls

### Hardened implementation

![Hardened MiniBank: TLS, browser security, least privilege, container isolation and scanning results](docs/media/secured-controls.webp)

- **Explicit authorization:** signed user tokens, service identities, roles and account ownership checks.
- **Browser security:** HTTPS, HTTP redirect, defensive response headers and protected cookies; origin validation for state-changing requests.
- **Container hardening:** read-only filesystems, non-root API UID, dropped capabilities, no-new-privileges, resource limits and optional custom seccomp.
- **Database least privilege:** separate service roles and transactional consistency.
- **Auditability:** structured events with optional forwarding and local stdout fallback.

<details>
<summary><strong>Reference implementation — educational comparison</strong></summary>

![Reference baseline architecture with the same business services and shared monitoring](docs/media/vulnerable-baseline.webp)

The reference baseline provides contrast for the security controls assessed in the report. It is not a deployment recommendation.

</details>

## DevSecOps and SIEM

![Animated flow from application audit events and DevSecOps checks to Elasticsearch and Kibana](docs/media/security-observability.gif)

*Illustrative animation; the technical report contains actual observations and screenshots.*

| Tool | Role |
|---|---|
| **pytest** | Functional, domain and integration tests |
| **Bandit** | Python static security analysis |
| **pip-audit** | Known dependency vulnerability auditing |
| **Ruff** | Linting and code quality |
| **mypy** | Static type checking |
| **YARA** | Rule-based file pattern scanning |

The hardened project's [documentation](secured%20mini%20bank/README.md) explains the development environment and security checks. To run the local Python tests, enter the secured directory and create a virtual environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

Test coverage depends on the enabled integration environment. Skipped tests are not considered passing.

The SIEM uses `minibank-logs` for application events, `minibank-alerts` for alerts, and dedicated YARA and DevSecOps result indexes. Kibana supports filtering by application and service. The lightweight Python alert watcher is a classroom detector, not a full enterprise SOC.

## Experimental results

The following snapshot is taken from the attached technical report's December 28–29, 2026 observations. It is not a live CI badge or a guarantee about future runs.

| Verification | Hardened | Reference baseline |
|---|---|---|
| Browser protection | HTTPS, defensive headers, protected cookies | Reduced protection |
| Authorization | Explicit checks and separated database roles | Weaker separation |
| Cross-origin control | HTTP 403; source balance unchanged | Reduced origin protection |
| Container privileges | API non-root, capabilities dropped | Broader privileges |
| pytest | **31 passed**, 9 skipped | Not presented |
| Bandit | **0 findings** | 2 medium findings |
| YARA | **0 / 6** matching files | 1 / 5 matching files |
| mypy | Domain check passed | Not presented |
| Ruff | Failed in latest reported run | Failed |
| pip-audit | Failed in latest reported run | Not presented |

**Interpretation:** the observed controls reduced the tested exposure and preserved transaction integrity in the recorded rejection scenario. YARA matches are rule matches, not proof of malware; zero matches are not proof that files are safe. Skipped tests and failed checks mean full security assurance has not been established.

## Repository guide

```text
.
├── secured mini bank/      # Hardened application and security controls
├── vulnerable mini bank/   # Educational reference implementation
├── siem/                   # Shared monitoring and alert watcher
├── scripts/                # Lab orchestration
└── docs/
    ├── media/              # Architecture diagrams and animated explainers
    └── MiniBank-Technical-Report-FR.pdf
```

See the [hardened implementation status](secured%20mini%20bank/STATUS.md) for earlier verification sessions and outstanding items.

## Technical report

[![Technical report](https://img.shields.io/badge/PDF-Read%20the%208--page%20report-DC2626?style=for-the-badge&logo=adobeacrobatreader&logoColor=white)](docs/MiniBank-Technical-Report-FR.pdf)

**[MiniBank — Sécurisation d’une application bancaire à microservices (PDF, French)](docs/MiniBank-Technical-Report-FR.pdf)**

The report documents the architecture, actual laboratory captures, before/after control comparison, DevSecOps results, constraints and future work.

## Limitations and roadmap

- Internal service communication uses isolated networks and service tokens, not complete mutual TLS or replay protection.
- Custom AppArmor profile enforcement is not fully verified; the report records the Docker default profile.
- Local audit delivery is bounded and may lose events during outages; stdout logging remains a fallback.
- Ruff and dependency audit results require follow-up; integration coverage and skipped tests remain limitations.
- Kubernetes orchestration, additional isolated VMs and an expanded SOC workflow are planned directions, not deployed features.

## References

- [NIST SP 800-207 — Zero Trust Architecture](https://doi.org/10.6028/NIST.SP.800-207)
- [RFC 7519 — JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519)
- [OWASP — Security Logging and Monitoring Failures](https://owasp.org/Top10/2021/A09_2021-Security_Logging_and_Monitoring_Failures/)

---

**Author:** [Marwane Haddane](https://github.com/Marwane-Haddane) · Engineering student, ENSA Fès

**Academic supervision:** Pr. Mohammed Airaj · Project 5 — Zero Trust Microservices (light)

*Built for security engineering education, reproducible local experiments and defensive research.*
