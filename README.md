# MiniBank comparison lab

This repository has two application versions only:

- [`secured mini bank/`](secured%20mini%20bank/): secured implementation.
- [`vulnerable mini bank/`](vulnerable%20mini%20bank/): intentionally vulnerable classroom baseline.

The repository root is for shared project documentation. The single Elasticsearch/Kibana stack is defined by `secured mini bank/compose.siem.yaml`; both apps can publish audit events to its `minibank-logs` index.

## Start the shared SIEM and secured bank

```bash
cd "secured mini bank"
./scripts/setup-lab.sh
docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml up --build -d --wait
```

Kibana: <http://127.0.0.1:5601>. Start the vulnerable bank in another terminal:

```bash
cd "vulnerable mini bank"
docker compose up --build -d --wait
```

The vulnerable Compose file joins the SIEM's `secured-minibank_siem` Docker
network. Keep the SIEM running while either app is being demonstrated. Both
apps have independent database volumes and separate browser ports. Do not bind
the intentionally vulnerable app to a public interface.

Use `docs/` for the project architecture and evidence notes. Per-version run
instructions are in each app folder's README.
