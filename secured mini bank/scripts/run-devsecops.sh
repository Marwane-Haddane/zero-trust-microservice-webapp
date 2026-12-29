#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."
result=0
python_bin=${PYTHON:-}
if [[ -z "$python_bin" ]]; then
    if [[ -x .venv/bin/python ]]; then python_bin="$PWD/.venv/bin/python"; else python_bin=python3; fi
fi
export_results=${BANK_SIEM_RESULTS:-1}
event_file="reports/devsecops/run-$(date -u +%Y%m%dT%H%M%S)-$$.jsonl"
if [[ "$export_results" == 1 ]]; then mkdir -p "$(dirname "$event_file")"; fi
run_check() {
    local check_name=$1
    shift
    printf '\n==> %s\n' "$check_name"
    local check_status=0
    "$@" || check_status=$?
    if [[ "$check_status" != 0 ]]; then result=1; fi
    if [[ "$export_results" == 1 ]]; then
        "$python_bin" - "$event_file" "$check_name" "$check_status" <<'PY'
import json
from datetime import datetime, UTC
from pathlib import Path
import sys
from uuid import uuid4
path, name, status = sys.argv[1:]
status = int(status)
event = {'@timestamp': datetime.now(UTC).isoformat(), 'event_id': str(uuid4()),
         'scan_id': Path(path).stem, 'service': 'devsecops',
         'event_type': 'devsecops_check_completed', 'check_name': name,
         'scan_outcome': 'passed' if status == 0 else 'failed', 'exit_code': status,
         'severity': 'INFO' if status == 0 else 'HIGH'}
with Path(path).open('a', encoding='utf-8') as stream:
    stream.write(json.dumps(event) + '\n')
PY
        if [[ $? != 0 ]]; then result=1; fi
    fi
}
run_check 'pytest' "$python_bin" -m pytest -q
run_check 'Bandit' "$python_bin" -m bandit -r services -ll
run_check 'pip-audit' "$python_bin" -m pip_audit -r requirements.txt
run_check 'Ruff' "$python_bin" -m ruff check services tests
run_check 'mypy (domain)' "$python_bin" -m mypy --strict services/domain.py
if [[ "$export_results" == 1 ]]; then
    run_check 'YARA' env "PYTHON=$python_bin" bash scripts/run-yara-siem.sh
    "$python_bin" scripts/publish-yara-events.py "$event_file" || result=1
else
    run_check 'YARA' "$python_bin" scripts/scan-yara.py
fi
exit "$result"
