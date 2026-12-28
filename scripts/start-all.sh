#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/scripts/banner.sh"
show_banner "Start All Stacks"

printf '==> 1/3 Starting shared SIEM stack (Elasticsearch + Kibana + alert_watcher)...\n'
bash "$ROOT/siem/scripts/start-siem.sh"

printf '\n==> 2/3 Starting Secured MiniBank (https://bank.lab.test:8443)...\n'
(
  cd "$ROOT/secured mini bank"
  bash scripts/setup-lab.sh
  docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml up --build -d --wait
)

printf '\n==> 3/3 Starting Vulnerable MiniBank (http://127.0.0.1:8081)...\n'
(
  cd "$ROOT/vulnerable mini bank"
  docker compose -f compose.yaml -f compose.siem.yaml up --build -d --wait
)

printf '\nAll stacks are running:\n'
printf '  Secured MiniBank:    https://bank.lab.test:8443\n'
printf '  Vulnerable MiniBank: http://127.0.0.1:8081\n'
printf '  Shared Kibana SIEM:  http://127.0.0.1:5601\n'
