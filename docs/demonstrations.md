# Demonstration checklist

Use the lab's own fictional accounts. Prepare a private browser window, the trusted local CA, and a running gateway. Start with a disposable lab database if running automated payment tests. Never capture passwords, cookies, private keys, or non-lab traffic. See [setup](setup.md) for tunnel, certificate trust, and log collection.

| Objective | Preconditions and safe procedure | Expected | Actual result | Evidence and screenshot |
| --- | --- | --- | --- | --- |
| 1. Normal login | Open lab HTTPS and sign in as Alice using her local demo password | Customer account and balance visible | Local API returned 200 | Capture the dashboard after login and `login_success` |
| 2. Invalid login | Try Alice once with an incorrect demo password | 401 with a generic message | 401 | Capture message and `login_denied` |
| 3. Missing token | Fresh browser context. Open `/api/accounts` | 401 | 401 | Capture response status and `session_denied` |
| 4. Expired token | Use local signing fixture and `test_expired_session`. The test generates a synthetic expired token in memory | 401 | 401 | Capture pytest result and `ExpiredSignatureError` audit reason |
| 5. Customer admin access | Sign in as Alice and visit `/api/admin` | 403 | 403. Admin also received 200 with aggregate count | Capture customer response and `admin_denied` |
| 6. Other customer's account | Sign in as Alice and request `/api/accounts/20000000-0000-4000-8000-000000000002` | 404 | 404 | Capture response and `account_denied` |
| 7. Payment validation | Run `test_payment_and_ownership` on a disposable fixture or enter a negative amount in that test | 422. Valid separate one-cent transfer commits | 422 and 201 | Capture test result, audit events, and transfer history |
| 8. Bound parameter regression | Run `test_login_and_access` with the ordinary quote-containing surname supplied by the test, plus valid Alice login | Invalid credential returns 401 and normal query still works | 401 and then 200 | Capture test result and parameter-bound query in source |
| 9. Bounded rate limiting | Run `test_bounded_rate_limit` against local gateway after a quiet interval. The test issues eight requests | At least one 429 | Four 429s in the recorded run | Capture gateway JSON with `limit=REJECTED` |
| 10. TLS on wire | Capture only 8443 on the chosen lab interface using Wireshark filter `tcp.port == 8443`. Reload the bank over HTTPS | ClientHello and encrypted Application Data | HTTPS verified in Ubuntu. Live Wireshark capture pending | Capture ClientHello and Application Data rows. Avoid adding TLS session keys to the capture |
| 11. CA trust | Open HTTPS from an isolated client before and after CA import | Trust failure followed by success | Both verified with Ubuntu HTTPS clients. Windows GUI evidence pending | Capture warning and verified certificate chain |
| 12. Container privileges | After Compose starts, inspect accounts with the commands below | Non-root, zero effective capabilities, no-new-privileges, seccomp filtering, and AppArmor when enabled | Compose validated. Runtime pending | Capture status output and security options |
| 13. Port isolation | After Compose starts, check `sudo docker compose ps` and host listeners. Check that the internal accounts route is unavailable through Nginx | Only gateway publishes TCP ports and route returns 404 | Static publishing checked. 404 verified with local Nginx. Runtime network isolation pending | Capture port list and 404 |
| 14. YARA | Run `bash scripts/run-yara-siem.sh` from the secured folder | Scan summary and per-file metadata appear in Elasticsearch and Kibana | Verified in the secured lab | Capture the YARA scan panels with timestamps |
| 15. DevSecOps | Run `BANK_SIEM_RESULTS=1 PYTHON=.venv/bin/python bash scripts/run-devsecops.sh` from the secured folder | pytest, Bandit, pip-audit, Ruff, mypy and YARA summaries appear in Elasticsearch and Kibana | Verified in the secured lab; check dates and current results | Capture the DevSecOps panel and real command output |

## Commands for evidence

```bash
sudo docker compose ps -a
sudo docker compose logs --no-log-prefix gateway authentication accounts payments
sudo docker compose exec accounts sh -c 'id && awk "/^(CapEff|NoNewPrivs|Seccomp):/" /proc/self/status && cat /proc/self/attr/current'
sudo docker inspect --format '{{.AppArmorProfile}} {{.HostConfig.ReadonlyRootfs}} {{.HostConfig.SecurityOpt}}' "$(sudo docker compose ps -q accounts)"
```

Run tests without credentials in command arguments. The first command below checks validators. The second uses the local loopback deployment and commits one cent between the fictional accounts per run. It also needs the original local secrets to sign an expired test token.

```bash
.venv/bin/python -m pytest -q
BANK_SECRETS="$PWD/secrets" BANK_INTEGRATION=1 .venv/bin/python -m pytest -q
```

Database grant tests can be enabled via `BANK_DB_TESTS=1` with a disposable loopback PostgreSQL instance and `DB_HOST`, `DB_PORT` set for that instance. PostgreSQL need not be published for the Compose lab.
