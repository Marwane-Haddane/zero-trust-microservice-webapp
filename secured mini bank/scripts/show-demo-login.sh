#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -r secrets/alice.password ]]; then
    printf 'Demo credentials are not initialized. Run ./scripts/setup-lab.sh first.\n' >&2
    exit 1
fi
cat <<'MSG'
Local demo login (keep this terminal private; do not include it in a screenshot):
MSG
printf 'Username: alice\nPassword: '
cat secrets/alice.password
printf '\n'
