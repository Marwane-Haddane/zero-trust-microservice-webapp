# Baseline architecture and comparison

This folder provides a runnable implicit-trust baseline application to compare
directly against `../secured mini bank/`.

## Architectural comparison

| Security control | Vulnerable baseline (`vulnerable mini bank/`) | Secured implementation (`secured mini bank/`) |
| --- | --- | --- |
| Transport security | Plain HTTP on `:8081`, no TLS | HTTPS TLS 1.2/1.3 on `:8443` with local CA |
| Session cookie | `bank_session`, no `Secure`, no `HttpOnly`, no `SameSite` | `__Host-bank-session`, `Secure`, `HttpOnly`, `SameSite=Strict` |
| Session token | Weak hardcoded HS256 secret, expiration not enforced | RS256 asymmetric JWT with strict `iss`/`aud`/`exp` checks |
| CSRF protection | None; state-changing `GET /api/payments/transfer` and unchecked `POST /api/payments` | `POST /api/payments` only + `same_origin` `Origin` header check + `SameSite=Strict` cookie |
| Password storage & SQL | Plaintext passwords and unparameterized login query | Argon2id hashes, constant-time dummy verification, parameterized SQL |
| Authorization & ownership | Missing `owner_id` check on `/api/accounts/{id}` and transfers; missing `admin` role check on `/api/admin` | Strict ownership checks, 404 on other customers' accounts, 403 on `/api/admin` for non-admins |
| Service-to-service trust | Implicit network trust; `/internal/*` unauthenticated and exposed via gateway | Signed short-lived HS256 service JWT (`payments-service` role, ≤60s TTL), 401 + 429 lockout after 5 failures |
| Transfer integrity | No positive-amount check, no balance floor, no row locking | Strict integer cents (`Compte` domain invariants), `FOR UPDATE` row locks, atomic transaction |
| Rate limiting | None on `/api/login` | Nginx `limit_req` (`2r/s`, burst 3, HTTP 429) |
| Database privileges | Single `postgres` superuser shared by all services | Three least-privilege roles (`bank_auth`, `bank_accounts`, `bank_payments`) |
| Network isolation | Single flat `bank_net` bridge | Eight isolated `internal: true` networks |
| Container hardening | Root (`UID 0`), writable rootfs, default capabilities | Non-root (`UID 10001`), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges`, seccomp |
| Monitoring & audit | Unstructured default logs | Structured JSON audit events + Elasticsearch/Kibana pipeline |
