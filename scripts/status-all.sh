#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/scripts/banner.sh"
show_banner "Lab Status"

printf '=== Shared SIEM (siem/) ===\n'
(cd "$ROOT/siem" && docker compose ps -a)

printf '\n=== Secured MiniBank (secured mini bank/) ===\n'
(cd "$ROOT/secured mini bank" && docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml ps -a)

printf '\n=== Vulnerable MiniBank (vulnerable mini bank/) ===\n'
(cd "$ROOT/vulnerable mini bank" && docker compose -f compose.yaml -f compose.siem.yaml ps -a)

printf '\n=== Elasticsearch index counts ===\n'
(cd "$ROOT/siem" && docker compose exec -T elasticsearch curl --fail --silent http://localhost:9200/minibank-logs/_count && printf '\n') || true
(cd "$ROOT/siem" && docker compose exec -T elasticsearch curl --fail --silent http://localhost:9200/minibank-alerts/_count && printf '\n') || true
