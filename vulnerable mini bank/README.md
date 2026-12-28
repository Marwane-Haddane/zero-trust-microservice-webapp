# Vulnerable Mini Bank (Baseline)

Intentionally insecure baseline version of MiniBank for side-by-side architectural
comparison with `../secured mini bank/` in an isolated university lab.

> **Warning**: Do not deploy this stack on a public network. It intentionally omits
> TLS, CSRF protections, authorization checks, service authentication, least-privilege
> database roles, and container hardening.

## Run on your Ubuntu lab

This stack uses project name `vulnerable-minibank` and defaults to port `8081` on
loopback (`127.0.0.1`), so it can run alongside `secured mini bank/` (`8443` / `8080`)
without port or volume conflicts.

Run standalone (without SIEM):

```bash
cd "vulnerable mini bank"
docker compose up --build -d --wait
```

Run connected to the shared `../siem/` stack (start `../siem/` first, or use `bash ../scripts/start-all.sh`):

```bash
cd "vulnerable mini bank"
docker compose -f compose.yaml -f compose.siem.yaml up --build -d --wait
```

Open `http://127.0.0.1:8081` (or bind to your lab host-only interface by setting
`VULN_BIND=192.168.100.20` before `docker compose up`).

Demo accounts initialized by `migrations/run.py`:
- `alice` / `alice123` (`20000000-0000-4000-8000-000000000001`, \$1,000.00)
- `bob` / `bob123` (`20000000-0000-4000-8000-000000000002`, \$1,000.00)
- `admin` / `admin123`

To make an explicit, authenticated lab transfer from Alice's account, provide
the destination UUID and amount in integer cents:

```bash
bash scripts/demo-checks.sh transfer 20000000-0000-4000-8000-000000000002 2500
```

This sends a normal POST request with Alice's session. The `csrf` command remains
read-only and only audits the vulnerable route and protections.

To reset the vulnerable database to its initial balances:

```bash
docker compose down -v
docker compose up --build -d --wait
```

## Side-by-side comparison checks (defensive inspection)

You can inspect the differences between the two running stacks directly from Ubuntu:

1. **Container hardening**:
   - Vulnerable: `docker compose exec -T accounts id` (runs as `uid=0(root)`, writable rootfs, default capabilities).
   - Secured: `cd "../secured mini bank" && bash scripts/demo-checks.sh hardening` (`UID: 10001`, `CapEff: 0`, `NoNewPrivs: 1`, `Seccomp: 2`, read-only rootfs).
2. **HTTP vs. HTTPS & security headers**:
   - Vulnerable: `curl -I http://127.0.0.1:8081/` (plain HTTP, `Server: nginx/...`, no CSP, no `X-Content-Type-Options`).
   - Secured: `curl -I --cacert "../secured mini bank/secrets/ca.crt" --resolve bank.lab.test:8443:127.0.0.1 https://bank.lab.test:8443/` (TLS 1.2/1.3, CSP, `nosniff`, `no-referrer`, `no-store`).
3. **Database least privilege**:
   - Vulnerable: all services share the `postgres` superuser on one flat Docker network (`bank_net`).
   - Secured: `cd "../secured mini bank" && bash scripts/demo-checks.sh permissions` verifies 3 separate least-privilege roles across isolated internal networks.
4. **CSRF protection verification (secured stack)**:
   - Secured: `cd "../secured mini bank" && bash scripts/demo-checks.sh csrf` confirms that cross-origin requests are rejected with HTTP 403 and balances remain unchanged.
   - Vulnerable: `bash scripts/demo-checks.sh csrf` reports the state-changing GET route from OpenAPI without sending a payment request.
   - See [BASELINE.md](BASELINE.md) for the full architectural comparison table.
