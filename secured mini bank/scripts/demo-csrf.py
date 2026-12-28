#!/usr/bin/env python3
"""Show that a cross-origin transfer attempt is rejected without ledger change."""
import os
import ssl
from pathlib import Path

import httpx

base = os.getenv("BANK_DEMO_URL", "https://bank.lab.test:8443")
origin = os.getenv("BANK_ORIGIN", base)
secrets = Path(os.getenv("BANK_SECRETS", "secrets"))
context = ssl.create_default_context(cafile=str(secrets / "ca.crt"))
source = "20000000-0000-4000-8000-000000000001"
destination = "20000000-0000-4000-8000-000000000002"

with httpx.Client(base_url=base, verify=context, trust_env=False, timeout=5,
                  headers={"Origin": origin}) as client:
    login = client.post("/api/login", json={
        "username": "alice", "password": (secrets / "alice.password").read_text().strip()
    })
    login.raise_for_status()
    before = next(a["balance_cents"] for a in client.get("/api/accounts").json()
                  if a["id"] == source)
    forged = client.post("/api/payments", headers={"Origin": "https://attacker.example"}, json={
        "source": source, "destination": destination, "cents": 1
    })
    after = next(a["balance_cents"] for a in client.get("/api/accounts").json()
                 if a["id"] == source)
    if forged.status_code != 403 or after != before:
        raise SystemExit(f"CSRF check FAILED: status={forged.status_code}, balance_changed={after != before}")
    print(f"Cross-origin request rejected: HTTP {forged.status_code}")
    print("Source balance unchanged: yes")
