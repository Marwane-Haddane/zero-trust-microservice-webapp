# Verification record

## Current demonstrated scope

| Area | Current status |
| --- | --- |
| Bank | Secured MiniBank Compose stack with HTTPS gateway, FastAPI services and PostgreSQL |
| Database | PostgreSQL stored in a Docker volume; service-specific grants checked from the containers |
| CSRF | Exact Origin validation on login, logout and transfer POST routes; session cookie is HttpOnly, Secure and SameSite Strict. The cross-origin demo check returns 403 and verifies no balance change |
| Monitoring | Elasticsearch and Kibana run through `secured mini bank/compose.siem.yaml`; application events and threshold alerts are indexed |
| YARA | On-demand Python-source scan publishes scan and per-file metadata to Elasticsearch |
| DevSecOps | pytest, Bandit, pip-audit, Ruff, mypy and YARA command summaries can be published to Elasticsearch and shown in Kibana |
| Suricata / Wazuh | Not used; their sample configuration files have been removed from the project |
| Vulnerable comparison | A runnable baseline is present; operation and comparison results are not yet verified in this record |

## Limits to preserve in the report

YARA scans the selected project Python sources with a classroom heuristic. DevSecOps results describe specific runs, not a guarantee that the application is vulnerability-free. The authentication threshold detector is a custom classroom component, not an Elastic Security detection rule. The Elasticsearch copy may be lost if the bounded queue is unavailable or full. The genuine screenshot placeholders remain until the user captures and supplies the images.
