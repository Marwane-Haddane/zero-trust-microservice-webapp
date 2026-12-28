"""Wait for the local classroom Kibana and import the supplied saved objects."""
from pathlib import Path
import time

import httpx

root = Path(__file__).resolve().parents[1]
with httpx.Client(base_url="http://127.0.0.1:5601", timeout=10, trust_env=False) as client:
    for attempt in range(120):
        try:
            ready = client.get("/api/status")
            if ready.status_code == 200:
                break
        except httpx.HTTPError:
            pass
        if attempt % 6 == 0:
            print("Waiting for Kibana readiness", flush=True)
        time.sleep(5)
    else:
        raise SystemExit("Kibana did not become ready")
    with (root / "monitoring/minibank-dashboard.ndjson").open("rb") as source:
        result = client.post("/api/saved_objects/_import?overwrite=true",
                             headers={"kbn-xsrf": "minibank-import"},
                             files={"file": ("minibank-dashboard.ndjson", source,
                                             "application/ndjson")})
    result.raise_for_status()
    report = result.json()
    print({"success": report.get("success"), "count": report.get("successCount"),
           "errors": report.get("errors", [])})
    if not report.get("success"):
        raise SystemExit(1)
