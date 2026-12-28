#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source "../scripts/banner.sh"
show_banner "Vulnerable MiniBank"
python_bin=${PYTHON:-}
if [[ -z "$python_bin" ]]; then
  if [[ -x ../secured\ mini\ bank/.venv/bin/python ]]; then python_bin="$(cd ../secured\ mini\ bank && pwd)/.venv/bin/python"; else python_bin=python3; fi
fi
export PYTHON="$python_bin"
BASE_URL="http://${VULN_BIND:-127.0.0.1}:${VULN_HTTP_PORT:-8081}"
case "${1:-status}" in
  status)
    docker compose -f compose.yaml -f compose.siem.yaml ps -a
    ;;
  headers)
    printf '=== Plain HTTP response headers (%s) ===\n' "$BASE_URL"
    curl -sSI "$BASE_URL/"
    ;;
  cookies)
    printf '=== Session cookie flags inspection (vulnerable baseline) ===\n'
    docker compose exec -T authentication python -c '
import inspect
from services.authentication import app
src = inspect.getsource(app._set_insecure_cookie)
for line in src.splitlines():
    if any(k in line for k in ("secure=", "httponly=", "samesite=", "algorithm=")):
        print(" ", line.strip())
'
    ;;
  hardening)
    for service in authentication accounts payments; do
      printf '\n%s (vulnerable baseline)\n' "$service"
      docker compose exec -T "$service" python -c 'from pathlib import Path; import os; print("UID:",os.getuid()); print("\n".join(x for x in Path("/proc/self/status").read_text().splitlines() if x.startswith(("CapEff:","NoNewPrivs:","Seccomp:")))); print("AppArmor:",Path("/proc/self/attr/current").read_text().strip())'
    done
    ;;
  permissions)
    printf '=== PostgreSQL role privileges (vulnerable baseline) ===\n'
    for service in authentication accounts payments; do
      printf '%s -> ' "$service"
      docker compose exec -T "$service" python -c '
from sqlalchemy import text
from services.common import database
with database().connect() as conn:
    user, is_super = conn.execute(text("SELECT current_user, rolsuper FROM pg_roles WHERE rolname = current_user")).one()
    print(f"db_user={user}, superuser={is_super} (NO least privilege)")
'
    done
    ;;
  transfer)
    destination=${2:?Usage: $0 transfer DESTINATION_UUID CENTS}
    cents=${3:?Usage: $0 transfer DESTINATION_UUID CENTS}
    [[ "$destination" =~ ^[0-9a-fA-F-]{36}$ && "$cents" =~ ^[1-9][0-9]*$ ]] || {
      printf 'Destination must be a UUID and cents must be a positive integer.\n' >&2
      exit 2
    }
    cookie_file=$(mktemp)
    trap 'rm -f "$cookie_file"' EXIT
    curl --fail-with-body --silent --show-error -c "$cookie_file" -X POST "$BASE_URL/api/login" \
      -H 'Content-Type: application/json' -d '{"username":"alice","password":"alice123"}' >/dev/null
    curl --fail-with-body --silent --show-error -b "$cookie_file" -X POST "$BASE_URL/api/payments" \
      -H 'Content-Type: application/json' \
      -d "{\"source\":\"20000000-0000-4000-8000-000000000001\",\"destination\":\"$destination\",\"cents\":$cents}"
    printf '\nAuthorized transfer submitted: %s cents to %s\n' "$cents" "$destination"
    ;;
  csrf)
    printf '=== CSRF defense configuration audit (vulnerable baseline, read-only) ===\n'
    docker compose exec -T payments python -c '
from services.payments.app import app
routes = [(sorted(r.methods), r.path) for r in app.routes if hasattr(r, "methods") and r.path.startswith("/api/payments")]
for methods, path in routes:
    print(f"Route: {methods} {path}")
print("Origin validation middleware: MISSING")
print("Cookie SameSite/HttpOnly/Secure flags: MISSING (see cookies check)")
print("Compare with secured mini bank: POST-only /api/payments + Origin check (HTTP 403) + SameSite=Strict")
'
    if [[ -n "${2:-}" ]]; then
      printf 'Requested target account for comparison: %s\n' "$2"
    fi
    gateway_status=$(curl --silent --output /dev/null --write-out '%{http_code}' "$BASE_URL/api/payments/transfer")
    printf 'Gateway response for GET route without parameters: HTTP %s; no payment submitted.\n' "$gateway_status"
    ;;
  devsecops)
    BANK_SIEM_RESULTS=1 PYTHON="$python_bin" bash scripts/run-devsecops.sh || true
    ;;
  monitoring)
    for idx in minibank-logs minibank-alerts minibank-yara minibank-devsecops; do
      printf '%s: ' "$idx"
      docker compose -f ../siem/compose.yaml exec -T elasticsearch curl --silent "http://localhost:9200/$idx/_count"
      printf '\n'
    done
    printf 'minibank-logs (app=vulnerable): '
    docker compose -f ../siem/compose.yaml exec -T elasticsearch curl --silent 'http://localhost:9200/minibank-logs/_count?q=app:vulnerable'
    printf '\n'
    printf 'minibank-logs (app=secured):    '
    docker compose -f ../siem/compose.yaml exec -T elasticsearch curl --silent 'http://localhost:9200/minibank-logs/_count?q=app:secured'
    printf '\n'
    ;;
  reset)
    docker compose down -v
    docker compose -f compose.yaml -f compose.siem.yaml up --build -d --wait
    ;;
  *) printf 'Usage: %s {status|headers|cookies|hardening|permissions|transfer DESTINATION_UUID CENTS|csrf [target-account]|devsecops|monitoring|reset}\n' "$0" >&2; exit 2 ;;
esac


# # 1. Log in as Alice and save the session cookie
# curl -c /tmp/vuln.cookies -X POST http://127.0.0.1:8081/api/login \
#   -H "Content-Type: application/json" \
#   -d '{"username":"alice","password":"alice123"}'

# # 2. Send a normal authorized transfer (replace destination UUID and cents as needed)
# curl -b /tmp/vuln.cookies -X POST http://127.0.0.1:8081/api/payments \
#   -H "Content-Type: application/json" \
#   -d '{"source":"20000000-0000-4000-8000-000000000001","destination":"20000000-0000-4000-8000-000000000002","cents":2500}'
