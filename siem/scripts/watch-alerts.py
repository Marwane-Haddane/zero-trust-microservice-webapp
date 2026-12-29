"""Classroom threshold & policy detector:
- Five authentication failures per peer in five minutes -> authentication_threshold_alert
- Any cross-origin request blocked by same_origin -> cross_origin_blocked_alert
"""
import time
from datetime import datetime, UTC

import httpx

AUTH_QUERY = {
    "size": 0,
    "query": {"bool": {"filter": [
        {"range": {"@timestamp": {"gte": "now-5m"}}},
        {"term": {"event_type": "auth_failed"}},
    ]}},
    "aggs": {"sources": {"terms": {"field": "src_ip", "size": 1000,
                                    "min_doc_count": 5}}},
}

ORIGIN_QUERY = {
    "size": 20,
    "sort": [{"@timestamp": {"order": "desc"}}],
    "query": {"bool": {"filter": [
        {"range": {"@timestamp": {"gte": "now-5m"}}},
        {"term": {"event_type": "origin_denied"}},
    ]}},
}

YARA_QUERY = {
    "size": 100,
    "sort": [{"@timestamp": {"order": "desc"}}],
    "query": {"bool": {"filter": [
        {"range": {"@timestamp": {"gte": "now-5m"}}},
        {"term": {"severity": "HIGH"}},
    ]}},
}

DEVSECOPS_QUERY = {
    "size": 100,
    "sort": [{"@timestamp": {"order": "desc"}}],
    "query": {"bool": {"filter": [
        {"range": {"@timestamp": {"gte": "now-5m"}}},
        {"term": {"event_type": "devsecops_check_completed"}},
        {"term": {"scan_outcome": "failed"}},
    ]}},
}

with httpx.Client(base_url="http://elasticsearch:9200", timeout=5, trust_env=False) as client:
    while True:
        try:
            response = client.post("/minibank-logs*/_search", json=AUTH_QUERY)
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

            origin_resp = client.post("/minibank-logs*/_search", json=ORIGIN_QUERY)
            if origin_resp.status_code != 404:
                origin_resp.raise_for_status()
                for hit in origin_resp.json().get("hits", {}).get("hits", []):
                    src = hit.get("_source", {})
                    identifier = f"origin-denied-{hit['_id']}"
                    alert = {
                        "@timestamp": src.get("@timestamp", datetime.now(UTC).isoformat()),
                        "event_type": "cross_origin_blocked_alert",
                        "severity": "HIGH",
                        "service": src.get("service", "payments"),
                        "endpoint": src.get("endpoint", "/api/payments"),
                        "src_ip": src.get("src_ip"),
                        "reason": src.get("reason") or "Cross-origin request blocked by Origin policy",
                    }
                    result = client.put(f"/minibank-alerts/_doc/{identifier}", json=alert)
                    result.raise_for_status()

            yara_resp = client.post("/minibank-yara*/_search", json=YARA_QUERY)
            if yara_resp.status_code != 404:
                yara_resp.raise_for_status()
                for hit in yara_resp.json().get("hits", {}).get("hits", []):
                    src = hit.get("_source", {})
                    identifier = f"yara-alert-{hit['_id']}"
                    alert = {
                        "@timestamp": src.get("@timestamp", datetime.now(UTC).isoformat()),
                        "event_type": "yara_detection_alert",
                        "severity": "HIGH",
                        "service": src.get("service", "yara"),
                        "app": src.get("app"),
                        "file": src.get("file"),
                        "matched_rules": src.get("matched_rules", []),
                        "reason": "YARA reported a high-severity match",
                    }
                    result = client.put(f"/minibank-alerts/_doc/{identifier}", json=alert)
                    result.raise_for_status()

            devsecops_resp = client.post("/minibank-devsecops*/_search", json=DEVSECOPS_QUERY)
            if devsecops_resp.status_code != 404:
                devsecops_resp.raise_for_status()
                for hit in devsecops_resp.json().get("hits", {}).get("hits", []):
                    src = hit.get("_source", {})
                    identifier = f"devsecops-failed-{hit['_id']}"
                    alert = {
                        "@timestamp": src.get("@timestamp", datetime.now(UTC).isoformat()),
                        "event_type": "devsecops_check_failed_alert",
                        "severity": "HIGH",
                        "service": src.get("service", "devsecops"),
                        "check_name": src.get("check_name"),
                        "scan_outcome": src.get("scan_outcome", "failed"),
                        "exit_code": src.get("exit_code"),
                        "scan_id": src.get("scan_id"),
                        "reason": f"DevSecOps check failed: {src.get('check_name', 'unknown check')}",
                    }
                    result = client.put(f"/minibank-alerts/_doc/{identifier}", json=alert)
                    result.raise_for_status()
        except httpx.HTTPError as error:
            print(f"Monitoring backend unavailable: {type(error).__name__}", flush=True)
        time.sleep(15)
