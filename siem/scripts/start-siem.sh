#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

docker compose up --build -d

ready=0
for attempt in $(seq 1 120); do
    if docker compose exec -T elasticsearch curl --fail --silent http://localhost:9200/ >/dev/null; then
        ready=1
        break
    fi
    sleep 5
done
[[ "$ready" == 1 ]] || { printf 'Elasticsearch did not become ready\n' >&2; exit 1; }

docker compose exec -T elasticsearch curl --fail --silent --show-error \
    -H 'Content-Type: application/json' \
    -X PUT http://localhost:9200/_index_template/minibank-security \
    --data-binary @- < monitoring/index-template.json
printf '\n'

PYTHON_BIN="${PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
    if [[ -x "../.venv/bin/python" ]]; then
        PYTHON_BIN="../.venv/bin/python"
    else
        PYTHON_BIN="python3"
    fi
fi
"$PYTHON_BIN" scripts/import-dashboard.py
