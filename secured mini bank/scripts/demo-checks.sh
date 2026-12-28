#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source "../scripts/banner.sh"
show_banner "Secured MiniBank"
if [[ -z "${PYTHON:-}" && -x "../.venv/bin/python" ]]; then
  PYTHON="$(cd .. && pwd)/.venv/bin/python"
fi
export PYTHON="${PYTHON:-python3}"
case "${1:-status}" in
  status)
    docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml ps -a
    ;;
  headers)
    printf '=== HTTPS response headers (bank.lab.test:8443) ===\n'
    curl -sSI --cacert secrets/ca.crt --resolve "bank.lab.test:8443:${BANK_BIND:-127.0.0.1}" https://bank.lab.test:8443/
    printf '=== HTTP -> HTTPS redirect (:%s) ===\n' "${BANK_HTTP_PORT:-8080}"
    curl -sSI "http://${BANK_BIND:-127.0.0.1}:${BANK_HTTP_PORT:-8080}/"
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
    for idx in minibank-logs minibank-alerts minibank-yara minibank-devsecops; do
      printf '%s: ' "$idx"
      docker compose -f ../siem/compose.yaml exec -T elasticsearch curl --silent "http://localhost:9200/$idx/_count"
      printf '\n'
    done
    ;;
  csrf)
    BANK_SECRETS="$PWD/secrets" "${PYTHON:-python3}" scripts/demo-csrf.py "${2:-}"
    ;;
  devsecops)
    BANK_SIEM_RESULTS=1 PYTHON="${PYTHON:-python3}" bash scripts/run-devsecops.sh
    ;;
  *) printf 'Usage: %s {status|headers|hardening|permissions|tests|csrf|monitoring|devsecops}\n' "$0" >&2; exit 2 ;;
esac
