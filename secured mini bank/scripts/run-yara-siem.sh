#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python_bin=${PYTHON:-python3}
event_file="reports/yara/scan-$(date -u +%Y%m%dT%H%M%S)-$$.jsonl"
scan_status=0
"$python_bin" scripts/scan-yara.py --events-file "$event_file" || scan_status=$?
[[ -s "$event_file" ]] || { printf 'No event artifact produced; scan failed.\n' >&2; exit 2; }
"$python_bin" scripts/publish-yara-events.py "$event_file"
exit "$scan_status"
