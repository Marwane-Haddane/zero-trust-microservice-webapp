#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-status}" in
  status)
    docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml ps -a
    ;;
  hardening)
    for service in authentication accounts payments; do
      printf '\n%s\n' "$service"
      docker compose exec -T "$service" python -c 'from pathlib import Path; import os; print("UID:",os.getuid()); print("\n".join(x for x in Path("/proc/self/status").read_text().splitlines() if x.startswith(("CapEff:","NoNewPrivs:","Seccomp:")))); print("AppArmor:",Path("/proc/self/attr/current").read_text().strip())'
    done
    ;;
  permissions)
    docker compose exec -T authentication python - bank_auth < scripts/verify-db-permissions.py
    docker compose exec -T accounts python - bank_accounts < scripts/verify-db-permissions.py
    docker compose exec -T payments python - bank_payments < scripts/verify-db-permissions.py
    ;;
  tests)
    BANK_INTEGRATION=1 BANK_SECRETS="$PWD/secrets" "${PYTHON:-python3}" -m pytest -q
    ;;
  monitoring)
    docker compose -f compose.yaml -f compose.siem.yaml exec -T elasticsearch curl --fail --silent --show-error http://localhost:9200/minibank-logs/_count
    printf '\n'
    docker compose -f compose.yaml -f compose.siem.yaml exec -T elasticsearch curl --fail --silent --show-error http://localhost:9200/minibank-alerts/_count
    printf '\n'
    ;;
  csrf)
    BANK_SECRETS="$PWD/secrets" "${PYTHON:-python3}" scripts/demo-csrf.py
    ;;
  *) printf 'Usage: %s {status|hardening|permissions|tests|monitoring|csrf}\n' "$0" >&2; exit 2 ;;
esac
