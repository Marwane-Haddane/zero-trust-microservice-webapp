# MiniBank Comparison Lab

This repository is organized into **three independent Docker Compose stacks**:

| Folder | Role | URL |
| --- | --- | --- |
| [`siem/`](siem/) | Shared Elasticsearch, Kibana, and threshold alert watcher (`minibank-siem` network) | <http://127.0.0.1:5601> |
| [`secured mini bank/`](secured%20mini%20bank/) | Zero Trust secured MiniBank implementation | <https://bank.lab.test:8443> |
| [`vulnerable mini bank/`](vulnerable%20mini%20bank/) | Intentionally vulnerable baseline for comparison | <http://127.0.0.1:8081> |

## Script organization

- **`scripts/`** (root): Lab-wide orchestration across all 3 stacks (`start-all.sh`, `stop-all.sh`, `status-all.sh`).
- **`siem/scripts/`**: Shared SIEM lifecycle (`start-siem.sh`, `watch-alerts.py`, `import-dashboard.py`).
- **`secured mini bank/scripts/`**: Secured-app setup, verification, CSRF check, hardening, DB permissions, DevSecOps, and YARA scripts.
- **`vulnerable mini bank/scripts/`**: Vulnerable baseline inspection script (`demo-checks.sh`).

## Quick start on Ubuntu

Start everything (shared SIEM + Secured MiniBank + Vulnerable MiniBank) in one command:

```bash
bash scripts/start-all.sh
```

Check all running containers and Elasticsearch counts:

```bash
bash scripts/status-all.sh
```

Stop all stacks:

```bash
bash scripts/stop-all.sh
```

In Kibana (<http://127.0.0.1:5601>), filter `minibank-logs` by `app: "secured"` vs. `app: "vulnerable"` (or by `service`) to compare both versions side by side. Both apps can also run standalone without `compose.siem.yaml`.

Use `docs/` for shared project architecture and evidence notes. Per-stack instructions are in each folder's README.
