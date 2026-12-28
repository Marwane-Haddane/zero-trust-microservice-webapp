# MiniBank: implementation and verification report

## Scope and threat model

This university lab models a fictional bank with a browser gateway,
authentication, accounts and payments services, and PostgreSQL. The trusted
computing base includes the host kernel, Docker daemon, service images and
secret provisioning. A valid browser session does not grant access to another
customer's account. Network access does not replace authorization.

## Baseline comparison

The baseline is documented in the adjacent vulnerable folder. It describes the
risk of relying on network location to authorize service requests. No executable
baseline or compromise evidence is included. The report must not claim an
observed baseline exploit.

## Secured request flow

The gateway terminates TLS. Browser sessions use secure HttpOnly cookies and
server-side role checks. Payments signs a service JWT for the internal accounts
ownership request. Accounts checks its signature, issuer, audience, subject,
role, lifetime and token ID. A token ID provides identification, not replay
prevention. Because the HS256 key is shared, either key holder could mint a token.

## Money and persistence

Amounts are integer cents. The Compte domain class rejects booleans, floating
point values, negative balances and nonpositive transfer amounts. Payments
checks the source domain invariant under database row locks and commits debit,
credit and history in one transaction. The two HTTP debit/credit calls proposed
by the blueprint are not introduced because they would require additional
distributed transaction handling to preserve this behavior.

## Host and container controls

The base Compose file runs API containers as UID 10001 with a read-only root
filesystem, dropped capabilities, no-new-privileges and resource limits. Custom
seccomp and AppArmor profiles are provided through an optional overlay. Their
runtime compatibility and enforcement require host verification and are not yet
claimed as observed results.

## Monitoring and supply chain

Security events include timestamps, service, status, route and direct peer IP.
Only verified browser identity is recorded as caller identity. JSON encoding
escapes embedded control characters. The optional Elastic pipeline uses a
bounded background queue and records events to stdout before attempting network
delivery. Queue overflow, shutdown and network failure can lose the Elasticsearch
copy. The classroom Elastic stack disables authentication, isolates its network
and binds Kibana to loopback; workloads on its network can access its index.

The DevSecOps script runs unit/property tests, static analysis, dependency audit,
lint and YARA heuristics. A clean static scan is not a proof of security. Actual
results belong in STATUS.md after each tool completes.

## Evidence and limitations

Docker access was granted using a per-user socket ACL. The deployed bank reached
healthy states, and its TLS, session, authorization, ownership, payment and rate
limiting tests passed. With integration enabled the suite reports 33 passed and
three database checks skipped; equivalent grant checks passed separately inside
each service container. The custom seccomp profile was corrected to permit the
init process's process-group operations and both services reached healthy states.
Bandit, pip-audit, Ruff, the domain type check and the YARA source scan passed.
AppArmor syntax validation passed, but loading the custom profile still requires
an authorized host command. Monitoring verification counted ten audit documents and one threshold alert;
Kibana imported all seven saved objects successfully. No successful baseline exploit or screenshot
evidence is claimed.
