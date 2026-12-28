# Plan implementation progress

The existing application uses three services and PostgreSQL. It retains its
transactional transfer design while the course plan is applied incrementally.

## Implemented in the existing stack

- Accounts verifies a short-lived service JWT on the internal ownership route.
  It checks the issuer, audience, signature, subject, role, token ID and lifetime.
- Docker Compose configures API containers to run as UID 10001, drop Linux
  capabilities, prevent privilege escalation and use read-only root filesystems.
- Application audit events are JSON with UTC timestamps. JSON encoding escapes
  control characters; credentials and request bodies must not be included.
- `scripts/run-devsecops.sh` runs pytest, Bandit, pip-audit and Ruff, and exits
  nonzero if a check fails or a required tool is missing. Install these tools in
  a dedicated development environment before running it.

## Remaining work

- Verify service authentication and transfers against the running Compose stack.
- Add suitable lockout behavior and structured security event fields.
- Design and verify Elastic ingestion and a Kibana dashboard with appropriate
  access controls and resource limits.
- Develop and verify custom seccomp and AppArmor profiles on the actual host.
- Add the remaining domain, security and supply-chain checks, including YARA.
- Prepare the report and demonstrations using actual verification evidence.

Docker's default seccomp and host AppArmor policies are not evidence that the
custom profiles in the plan have been created or tested. Never present a check
as passed until its output has been captured on the intended environment.
