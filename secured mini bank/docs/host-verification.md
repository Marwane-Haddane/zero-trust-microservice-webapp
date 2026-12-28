# Verification on the Ubuntu host

Run from the secured folder in your own terminal with authorized Docker access.
Docker socket access has been granted to the agent user. Sudo elevation remains blocked by the agent session, so loading a new AppArmor profile requires your normal terminal.

1. Run `./scripts/setup-lab.sh` once, then `docker compose up --build -d --wait`.
2. Confirm all API containers are healthy with `docker compose ps`.
3. For each API, run `docker compose exec accounts sh -c 'id; grep -E "CapEff|Seccomp|NoNewPrivs" /proc/self/status'`, replacing `accounts` with `payments` and `authentication` as appropriate.
4. Expected: non-root UID, CapEff zero, NoNewPrivs 1, Seccomp 2.
5. Load the optional profile: `sudo apparmor_parser -r security/apparmor/minibank-api`.
6. Validate the optional overlay using `docker compose -f compose.yaml -f compose.hardening.yaml config --quiet`, then run `docker compose -f compose.yaml -f compose.hardening.yaml up --build -d --wait`.
7. Repeat functional checks and inspect host audit denials. The custom syscall allow-list and AppArmor profile are drafts until these checks pass; availability depends on the kernel and Python image. The base deployment retains Docker's default profiles.
8. Start monitoring with `docker compose -f compose.yaml -f compose.siem.yaml up -d`. In Kibana, open Stack Management / Saved Objects / Import and select `monitoring/minibank-dashboard.ndjson`. The artifact contains a data view, four saved searches and a dashboard. Import compatibility and event ingestion must be checked live.

Use the original TLS hostname and CA for browser checks. The optional monitoring
stack reserves up to 2 GB in addition to the bank. Keep Kibana on loopback and
use an SSH tunnel for remote viewing. Elasticsearch is not published to the host.

Do not remove volumes to retry a failed startup unless disposable test data may
be deleted. Do not claim screenshots, live alerts or profile enforcement before
observing the corresponding output.
