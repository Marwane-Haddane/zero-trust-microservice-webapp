#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
REPO_ROOT="$(cd .. && pwd)"
python_bin=${PYTHON:-}
if [[ -z "$python_bin" ]]; then
  if [[ -x ../secured\ mini\ bank/.venv/bin/python ]]; then python_bin="$(cd ../secured\ mini\ bank && pwd)/.venv/bin/python"; else python_bin=python3; fi
fi
export_results=${BANK_SIEM_RESULTS:-0}
scan_id="vuln-devsecops-$(date -u +%Y%m%dT%H%M%S)-$$"
result=0

publish_bulk() {
  local ndjson="$1"
  docker compose -f "$REPO_ROOT/siem/compose.yaml" exec -T elasticsearch \
    curl --fail --silent --show-error \
    -H 'Content-Type: application/x-ndjson' \
    -X POST 'http://localhost:9200/_bulk?refresh=wait_for' \
    --data-binary @- <<< "$ndjson" >/dev/null
}

run_check() {
  local check_name="$1"
  shift
  printf '\n==> [Vulnerable Baseline] %s\n' "$check_name"
  local status=0
  "$@" || status=$?
  if [[ "$status" != 0 ]]; then result=1; fi
  if [[ "$export_results" == 1 ]]; then
    local payload
    payload="$("$python_bin" - "$scan_id" "$check_name" "$status" <<'PY'
import json, sys
from datetime import UTC, datetime
from uuid import uuid4

scan_id, name, status = sys.argv[1:]
status = int(status)
event_id = str(uuid4())
doc = {
    "@timestamp": datetime.now(UTC).isoformat(),
    "event_id": event_id,
    "scan_id": scan_id,
    "app": "vulnerable",
    "service": "devsecops",
    "event_type": "devsecops_check_completed",
    "check_name": f"vulnerable: {name}",
    "scan_outcome": "passed" if status == 0 else "failed",
    "exit_code": status,
    "severity": "INFO" if status == 0 else "HIGH",
}
print(json.dumps({"index": {"_index": "minibank-devsecops", "_id": event_id}}))
print(json.dumps(doc, ensure_ascii=True))
PY
)"
    publish_bulk "$payload" || printf 'Warning: could not publish %s to Elasticsearch\n' "$check_name" >&2
  fi
}

run_yara() {
  "$python_bin" - "$ROOT" "$REPO_ROOT" "$scan_id" "$export_results" <<'PY'
import json, subprocess, sys, time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import yara

vuln_root = Path(sys.argv[1])
repo_root = Path(sys.argv[2])
scan_id = sys.argv[3]
export_results = sys.argv[4] == "1"
rule_path = repo_root / "secured mini bank/security/yara_rules/suspicious_python.yar"

rules = yara.compile(filepath=str(rule_path))
started = time.monotonic()
events = []
examined = matched = 0

def emit(event_type, severity="INFO", **fields):
    event = {
        "@timestamp": datetime.now(UTC).isoformat(),
        "event_id": str(uuid4()),
        "scan_id": scan_id,
        "app": "vulnerable",
        "service": "yara",
        "event_type": event_type,
        "severity": severity,
        "engine_version": yara.__version__,
        **fields,
    }
    events.append(event)
    print(json.dumps(event, ensure_ascii=True), flush=True)

emit("yara_scan_started", scope="vulnerable/services/**/*.py")
for path in sorted((vuln_root / "services").rglob("*.py")):
    examined += 1
    matches = [str(m) for m in rules.match(str(path), timeout=10)]
    matched += bool(matches)
    emit(
        "yara_file_result",
        "HIGH" if matches else "INFO",
        file="vulnerable/" + str(path.relative_to(vuln_root)),
        matched_rules=matches,
        scan_outcome="match" if matches else "clean",
    )

emit(
    "yara_scan_completed",
    "HIGH" if matched else "INFO",
    scan_outcome="match" if matched else "clean",
    files_examined=examined,
    matched_files=matched,
    error_count=0,
    duration_ms=round((time.monotonic() - started) * 1000),
)

if export_results:
    lines = []
    for event in events:
        lines.append(json.dumps({"index": {"_index": "minibank-yara", "_id": event["event_id"]}}))
        lines.append(json.dumps(event, ensure_ascii=True))
    subprocess.run(
        [
            "docker", "compose", "-f", str(repo_root / "siem/compose.yaml"),
            "exec", "-T", "elasticsearch", "curl", "--fail", "--silent", "--show-error",
            "-H", "Content-Type: application/x-ndjson", "-X", "POST",
            "http://localhost:9200/_bulk?refresh=wait_for", "--data-binary", "@-",
        ],
        input="\n".join(lines) + "\n",
        text=True,
        check=False,
    )

raise SystemExit(1 if matched else 0)
PY
}

run_check "Bandit" "$python_bin" -m bandit -r services -ll
run_check "Ruff" "$python_bin" -m ruff check services
run_check "YARA" run_yara

exit "$result"
