# Shared SIEM Stack (`siem/`)

Independent Elasticsearch + Kibana + threshold alert watcher stack shared by both
`../secured mini bank/` and `../vulnerable mini bank/`.

## What it provides

- Creates the shared internal Docker network `minibank-siem`.
- Stores logs from both apps in `minibank-logs`:
  - Secured events: `app: "secured"`, `service: "authentication" | "accounts" | "payments"`
  - Vulnerable events: `app: "vulnerable"`, `service: "vulnerable-authentication" | "vulnerable-accounts" | "vulnerable-payments"`
- Runs `alert_watcher` (`scripts/watch-alerts.py`) writing threshold alerts to `minibank-alerts`.
- Imports the Kibana dashboard from `monitoring/minibank-dashboard.ndjson`.

## Start standalone

```bash
cd siem
bash scripts/start-siem.sh
```

Kibana is available at <http://127.0.0.1:5601>.
