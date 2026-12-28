# Security controls

| Control | Implementation |
| --- | --- |
| Identity | Argon2id password hashing, 15-minute RS256 JWT with required claims, and verifier-only public keys on accounts and payments |
| Browser session | Secure, HttpOnly, SameSite Strict cookie scoped to the exact host and strict Origin checks on login, logout and transfers |
| Authorization | Verified administrator role and server-side account ownership. Payment authorization is repeated inside the transfer transaction |
| Workload identity | Payments signs a 60-second service JWT with a dedicated shared secret; accounts checks the signature, issuer, audience, subject, role, token ID and lifetime. Nginx has no public route to the internal route and strips inbound Authorization on forwarded requests |
| Data access | Bound SQL parameters, separate PostgreSQL roles and networks, transactional migrations, and no published PostgreSQL port |
| Transport | Lab CA, DNS SAN certificate, HTTPS redirect, TLS 1.2/1.3 and restricted gateway port binding |
| Containers | Non-root UIDs, dropped capabilities, no-new-privileges, read-only root filesystems, bounded tmpfs, CPU/memory/PID limits and health checks |
| Logs | Bounded Docker logs. Nginx records method, normalized path, status, TLS protocol and limiter decision. Application audit events use synthetic IDs and avoid request bodies and credentials |
| Secrets | Individual file mounts only where needed. The host directory is private and ignored by Git. The CA private key has no container mount |

Compose leaves Docker's default seccomp profile active and uses the host's default AppArmor policy when enabled. Check both live using the demonstration instructions. Internal HTTP carries the short-lived service token in plaintext on the isolated Docker bridge; a captured token can be replayed until it expires. The shared signing secret is available to both services, so either service could mint a token. Protect the host and Docker daemon. The browser logout clears the cookie, and issued tokens remain usable until their expiry if copied. The lab does not implement centralized revocation, durable application audit storage, or production-grade workload mTLS. Treat the lab certificates and demo users as disposable test identities.
