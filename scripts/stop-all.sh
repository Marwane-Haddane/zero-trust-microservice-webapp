#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

(cd "$ROOT/vulnerable mini bank" && docker compose -f compose.yaml -f compose.siem.yaml down)
(cd "$ROOT/secured mini bank" && docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml down)
(cd "$ROOT/siem" && docker compose down)
