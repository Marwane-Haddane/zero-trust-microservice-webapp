#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose build
docker compose -f compose.yaml -f compose.siem.yaml up -d --no-deps elasticsearch kibana
ready=0
for attempt in $(seq 1 120); do
    if docker compose -f compose.yaml -f compose.siem.yaml exec -T elasticsearch curl --fail --silent http://localhost:9200/ >/dev/null; then
        ready=1
        break
    fi
    sleep 5
done
[[ "$ready" == 1 ]] || { printf 'Elasticsearch did not become ready\n' >&2; exit 1; }
docker compose -f compose.yaml -f compose.siem.yaml exec -T elasticsearch curl --fail --silent --show-error -H 'Content-Type: application/json' -X PUT http://localhost:9200/_index_template/minibank-security --data-binary @- < monitoring/index-template.json
docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml up -d --wait
"${PYTHON:-python3}" scripts/import-dashboard.py
