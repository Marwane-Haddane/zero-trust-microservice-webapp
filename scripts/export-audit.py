"""Extract only recognized audit events from docker compose logs --no-log-prefix."""
import json
import sys

EVENTS = {
    "gateway", "login_denied", "login_success", "logout", "session_denied",
    "invalid_input", "origin_denied", "admin_denied", "admin_access",
    "account_denied", "transfer_denied", "transfer_insufficient_funds",
    "transfer_success", "database_error", "service_auth_denied", "service_call_failed",
}
for line in sys.stdin:
    try:
        record = json.loads(line)
    except ValueError:
        continue
    if isinstance(record, dict) and record.get("event") in EVENTS:
        print(json.dumps(record), flush=True)
