# Verification record

## Observed results

| Check | Result |
| --- | --- |
| Host resources | Ubuntu 26.04.1 LTS, 3.3 GiB RAM, 1.6 GiB available RAM, 7.9 GiB free disk at inspection |
| Compose configuration | `docker compose config --quiet` passed. Registry manifests resolved for every base image |
| Python and frontend | Dependencies installed in the project virtual environment. `pip check` and `node --check frontend/app.js` passed |
| Database | PostgreSQL 18.7 initialized in a private temporary directory. Migration 001 applied and a second invocation returned successfully. Three database roles had the expected grants |
| API and proxy | Three service health checks reported OK. Nginx 1.28.3 passed config validation and proxied HTTPS traffic |
| Automated tests | `14 passed in 8.84s`. Includes six validation cases, five HTTPS scenarios, and three role-grant checks |
| TLS | OpenSSL verified the certificate hostname against the lab CA. HTTPS verification rejected the untrusted chain and accepted it with the lab CA. HTTP returned a 308 redirect |
| Audit | Observed two denied logins, four successful logins, one denied account lookup, one denied admin request, one successful transfer and four gateway 429 responses during the test run |
| IDS | Suricata 8.0.3 replayed a synthetic 10-packet PCAP. EVE contained one alert each for 1000001 (TLS SNI) and 1000002 (HTTP redirect request) |
| Docker runtime | Blocked by Unix socket permissions. The session's no-new-privileges setting also prevented sudo. Container startup, runtime profiles and isolation require Ubuntu terminal verification |
| Windows, live capture and SIEM | Windows tunnel, browser trust UI, Wireshark, live Suricata interface capture and Wazuh alerting pending |

## Test conditions

The local run used official Ubuntu packages extracted into a temporary directory,
without installing system services. PostgreSQL used loopback port 55432 and a
disposable database. The three Uvicorn processes ran on loopback ports
18001–18003. A temporary copy of the Nginx configuration substituted loopback
upstreams for Docker DNS and used the same routes, HTTPS port, certificate,
headers, and rate limit. Pytest ran with `BANK_INTEGRATION=1 BANK_DB_TESTS=1`.
The offline Suricata replay used the packaged configuration and the repository's
rule file. No live network packets were required for the IDS fixture.

## Docker deployment follow-up

After converting the tmpfs declarations to structured volume mounts, the
operator's `docker compose up -d --wait` showed PostgreSQL, all three APIs and
Nginx healthy. The one-shot migration exited and its completion condition
allowed the APIs to start.

Independent live checks on Ubuntu returned HTTP 200 for the HTTPS dashboard,
CSS, JavaScript and payment history. TLS verification succeeded with the lab
CA. The only host listeners on the checked bank, PostgreSQL and API ports
were 127.0.0.1:8080 and 127.0.0.1:8443. The deployed stack passed 10 pytest
cases covering validation, gateway TLS, login, expired sessions,
authorization and rate limiting. Three direct PostgreSQL grant checks were
skipped and the balance-changing test was deselected for this live run.
Separate payment checks returned 422 for invalid input, 404 for a source
owned by another customer, and 409 for insufficient funds. The balance was
unchanged. A successful transfer was already verified on the disposable
host-process fixture.

Windows browser access, live capture, container security profile inspection
and Wazuh alerts remain pending.
