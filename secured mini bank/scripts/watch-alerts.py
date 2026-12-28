"""Classroom threshold detector: five denied requests per peer in five minutes."""
import time
from datetime import datetime, UTC

import httpx

QUERY = {
    "size": 0,
    "query": {"bool": {"filter": [
        {"range": {"@timestamp": {"gte": "now-5m"}}},
        {"term": {"event_type": "auth_failed"}},
    ]}},
    "aggs": {"sources": {"terms": {"field": "src_ip", "size": 1000,
                                    "min_doc_count": 5}}},
}

with httpx.Client(base_url="http://elasticsearch:9200", timeout=5, trust_env=False) as client:
    while True:
        try:
            response = client.post("/minibank-logs*/_search", json=QUERY)
            if response.status_code != 404:
                response.raise_for_status()
                for source in response.json().get("aggregations", {}).get("sources", {}).get("buckets", []):
                    peer = source["key"]
                    identifier = f"auth-threshold-{int(time.time()) // 300}-{peer}"
                    alert = {"@timestamp": datetime.now(UTC).isoformat(),
                             "event_type": "authentication_threshold_alert", "severity": "HIGH",
                             "src_ip": peer, "failure_count": source["doc_count"],
                             "reason": "At least five authentication failures in five minutes"}
                    result = client.put(f"/minibank-alerts/_doc/{identifier}", json=alert)
                    result.raise_for_status()
        except httpx.HTTPError as error:
            print(f"Monitoring backend unavailable: {type(error).__name__}", flush=True)
        time.sleep(15)
