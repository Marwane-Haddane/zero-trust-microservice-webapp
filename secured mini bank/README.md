# Secured Mini Bank

YARA and the six DevSecOps check summaries can now be published to Elasticsearch.
See [YARA/Elastic usage](docs/yara-elastic.md) for the commands and dashboard panels.

The French eight-page report is in [report-latex/](report-latex/), with editable LaTeX source, a compiled PDF and a screenshot checklist. Its seven image placeholders are ready for genuine lab screenshots.

For Alice's local demo login, run `./scripts/show-demo-login.sh` in a private terminal. To show CSRF protection, run `bash scripts/demo-checks.sh csrf`; it checks that a cross-origin payment request is rejected and leaves the source balance unchanged. The PostgreSQL database is stored in the Docker volume `secured-minibank_database`, not a `.db` file; inspect it with `docker volume ls` and use `bash scripts/demo-checks.sh permissions` for the service-role checks.

For an explicit authenticated demo transfer, provide the recipient UUID and
integer cents:

```bash
bash scripts/demo-checks.sh transfer 20000000-0000-4000-8000-000000000002 2500
```

The shared Elasticsearch/Kibana stack lives in [`../siem/`](../siem/). Start the
SIEM first (or run `bash ../scripts/start-all.sh` from the repository root), then
attach this stack with `docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml up --build -d --wait`.
Both `secured mini bank/` (`app: "secured"`) and `vulnerable mini bank/`
(`app: "vulnerable"`) publish events to the same `minibank-logs` index.

For an English 8–10 minute recording, use [the timed narration](docs/demo-script-english.md) and [recording preparation guide](docs/recording-guide.md). Terminal demonstrations use `bash scripts/demo-checks.sh` with the documented subcommands. Check [STATUS.md](STATUS.md) for completion limits before presenting the project.

For screenshot timing and exact filenames that match the report placeholders,
use [the five-minute screenshot checklist](docs/screenshots-five-minute.md).

This is a separate copy of the existing secured application and its current changes. From this directory, run `./scripts/setup-lab.sh` to create its own local secrets, then `docker compose up --build -d --wait`. Its Compose project and database volume are separate from the parent application's. Both gateways default to the same host ports, so stop the other stack or set `BANK_BIND`, `BANK_HTTP_PORT`, and `BANK_ORIGIN` appropriately before running both.

This copy and the parent application are independent; changes to one do not automatically update the other. The service JWTs currently use a shared signing secret and HTTP on an isolated network; they do not provide encryption or replay protection.

The accounts ownership endpoint temporarily blocks a source after five invalid service tokens in five minutes. This guard is in memory, per process and keyed by the direct peer IP; it resets on restart, can affect clients sharing an IP, and is not a distributed rate limiter. The fifth failure returns 401; subsequent requests during the window return 429. Valid tokens with an unauthorized role return 403.

Run `../.venv/bin/python -m pytest -q` for local unit tests if the parent virtual environment exists. The integration tests require the disposable stack and explicit environment flags described in `tests/test_bank.py`.

For a separate development environment, run `python3 -m venv .venv` and `.venv/bin/python -m pip install -r requirements-dev.txt`, then `PYTHON=.venv/bin/python ./scripts/run-devsecops.sh`. The checks publish summaries and YARA results to the shared SIEM by default; set `BANK_SIEM_RESULTS=0` for local-only output. This includes Hypothesis, which is required for the domain property tests.

Run `bash scripts/verify-host.sh` from an authorized Docker terminal for the base stack and live capability checks. It starts the stack and leaves it running. See [host verification](docs/host-verification.md) for the remaining profile and monitoring checks.

## Shared Elastic monitoring (`../siem/`)

Start the independent SIEM stack first with `bash ../siem/scripts/start-siem.sh` (which starts Elasticsearch, Kibana, and `alert_watcher`, installs `../siem/monitoring/index-template.json`, and imports `../siem/monitoring/minibank-dashboard.ndjson`). Then attach this app with `docker compose -f compose.yaml -f compose.siem.yaml up --build -d`. Kibana is available at `http://127.0.0.1:5601`. The SIEM disables Elastic authentication for a disposable classroom lab: Kibana is bound to loopback and Elasticsearch is only on the internal `minibank-siem` network. Do not expose this stack to untrusted users or store sensitive information in it.

Live verification completed: seven saved objects imported successfully, ten audit documents were counted, and a threshold alert was created after five controlled authentication rejections. The lightweight alert_watcher service checks every 15 seconds for at least five authentication failures per direct peer in five minutes. Its bounded aggregation covers up to 1,000 sources, and it updates one alert per peer per five-minute bucket. It is a classroom threshold detector rather than an Elastic Security detection-rule deployment. Public gateway requests share the gateway's peer address in application logs. AppArmor loading and enforcement remain pending.

This VM had approximately 1.4 GB free after installing the monitoring images. The lab uses byte-based Elasticsearch disk watermarks (512/384/256 MB), bounded container logs and memory limits. Keep the data disposable and monitor free disk space.

Audit events always go to container stdout. With the overlay enabled they are also queued for Elasticsearch, with a bounded in-memory queue and a two-second network timeout. Events may be lost from Elasticsearch when the queue is full or the service is unavailable; stdout remains the fallback, subject to Docker's log rotation. The stack requires additional memory and has not been verified on this machine. Stop it with `docker compose -f compose.yaml -f compose.siem.yaml down`; avoid `-v` if you need to retain its data.
