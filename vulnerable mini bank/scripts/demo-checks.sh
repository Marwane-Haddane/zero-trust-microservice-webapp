#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source "../scripts/banner.sh"
show_banner "Vulnerable MiniBank"
if [[ -z "${PYTHON:-}" && -x "../.venv/bin/python" ]]; then
  PYTHON="$(cd .. && pwd)/.venv/bin/python"
fi
export PYTHON="${PYTHON:-python3}"
case "${1:-status}" in
  status)
    docker compose ps -a
    ;;
  hardening)
    for service in authentication accounts payments; do
      printf '\n%s (vulnerable baseline)\n' "$service"
      docker compose exec -T "$service" python -c 'from pathlib import Path; import os; print("UID:",os.getuid()); print("\n".join(x for x in Path("/proc/self/status").read_text().splitlines() if x.startswith(("CapEff:","NoNewPrivs:","Seccomp:")))); print("AppArmor:",Path("/proc/self/attr/current").read_text().strip())'
    done
    ;;
  headers)
    curl -sSI "http://${VULN_BIND:-127.0.0.1}:${VULN_HTTP_PORT:-8081}/"
    ;;
  devsecops)
    BANK_SIEM_RESULTS=1 PYTHON="${PYTHON:-python3}" bash scripts/run-devsecops.sh || true
    ;;
  reset)
    docker compose down -v
    docker compose -f compose.yaml -f compose.siem.yaml up --build -d --wait
    ;;
  *) printf 'Usage: %s {status|hardening|headers|devsecops|reset}\n' "$0" >&2; exit 2 ;;
esac
