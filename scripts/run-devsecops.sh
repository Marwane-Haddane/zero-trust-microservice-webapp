#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."

# Run every check and report missing tools as failures rather than silently passing.
result=0
run_check() {
    printf '\n==> %s\n' "$1"
    shift
    if ! "$@"; then
        result=1
    fi
}

python_bin=${PYTHON:-python3}
run_check 'Unit and available integration tests' "$python_bin" -m pytest -q
run_check 'Bandit static analysis' "$python_bin" -m bandit -r services -ll
run_check 'Dependency audit' "$python_bin" -m pip_audit -r requirements.txt
run_check 'Ruff lint' "$python_bin" -m ruff check services tests
exit "$result"
