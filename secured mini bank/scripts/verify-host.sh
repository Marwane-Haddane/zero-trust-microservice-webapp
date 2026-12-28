#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker info >/dev/null
docker compose config --quiet
docker compose -f compose.yaml -f compose.siem.yaml -f compose.hardening.yaml config --quiet
./scripts/setup-lab.sh
docker compose up --build -d --wait
docker compose ps
for service in authentication accounts payments; do
    docker compose exec -T "$service" python -c 'from pathlib import Path; import os; s=Path("/proc/self/status").read_text(); print("uid",os.getuid()); print("\n".join(x for x in s.splitlines() if x.startswith(("CapEff:","NoNewPrivs:","Seccomp:")))); assert os.getuid()!=0; assert "CapEff:\t0000000000000000" in s; assert "NoNewPrivs:\t1" in s; assert "Seccomp:\t2" in s'
done
printf '\nBase stack is running. Follow docs/host-verification.md for optional profile and SIEM verification.\n'
