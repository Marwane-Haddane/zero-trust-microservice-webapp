#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../secured mini bank"
./scripts/setup-lab.sh
docker compose -f compose.yaml -f compose.siem.yaml up --build -d --wait
