# MiniBank recording script — English, 8–10 minutes

Target length: approximately 9 minutes 45 seconds, including terminal execution.
Rehearse once; shorten the explanations if commands take longer on the VM.

## Before pressing Record

Follow recording-guide.md for the local CA, hostname, private preparation of the
demo password, readable text size and microphone check. Keep the bank, Kibana,
this script and one terminal ready. Start in the secured folder. This session's
demo terminal can use these settings, entered before recording:

```bash
cd "/home/marwane/zero-trust-bank/secured mini bank"
export PYTHON=/home/marwane/zero-trust-bank/.venv/bin/python
export PYTHONPATH=/tmp/minibank-complete-tools
```

The temporary tools directory is specific to this session. For later recordings,
install requirements-dev.txt in a persistent virtual environment instead.

## 0:00–0:45 — Introduce the scope

Show the two folders and then the secured application's overview.

“Hello. This is MiniBank, a university security project for a fictional banking
application. The system includes a browser interface, an HTTPS gateway,
authentication, accounts and payments services, and a PostgreSQL database.

This demonstration shows the secured implementation and the results that were
verified. The vulnerable folder currently contains a conceptual baseline. It
explains why being connected to a private network is not sufficient authority,
but it does not contain a runnable vulnerable application or an executed exploit.”

## 0:45–1:40 — Show deployment and sign-in

Run `bash scripts/demo-checks.sh status`. Then open
`https://bank.lab.test:8443` and sign in as Alice using the prepared password.

“The bank services are running in separate containers. The API and database
health checks are passing. The migration container exited with status zero,
which means its setup job completed successfully.

The browser connects through the lab's HTTPS gateway. User passwords are stored
as Argon2 hashes. After sign-in, the application issues a short-lived signed
session in a secure HttpOnly cookie. The server checks the session and the user's
permissions for protected requests. I am not displaying cookies, passwords or
signing keys in this recording.”

## 1:40–2:35 — Make a legitimate transfer

Show the starting balance. Send USD 0.01 to
`20000000-0000-4000-8000-000000000002`. Show the updated balance and history.

“Here is Alice's account and transaction history. I am sending one cent to the
other fictional account. The successful result appears in the history and the
source balance changes by one cent.

The backend represents money as integer cents. It rejects booleans, floating
point values, negative balances and invalid transfer amounts. The database
transaction locks the relevant rows, checks ownership again, and commits both
balance changes together with the history entry. This prevents a partial transfer
where only one side is updated.”

## 2:35–4:00 — Run the verification suite

Run `bash scripts/demo-checks.sh tests`. Keep the final result visible.

“I am now running the verification suite against this disposable lab. It checks
HTTPS, sessions, access to another customer's account, administrator permissions,
transfer validation and rate limiting. The local service-token tests also check
required claims, expiration, audience, role and lifetime. The lockout test checks
the transition from repeated authentication failures to a temporary block.

The property test generates different balances and transfer amounts and checks
that a transfer conserves the total amount of money. The expected current result
is thirty-three passing tests and three skipped host database checks. Those
database checks are verified inside the service containers in the next section.
Any unexpected failure should be investigated before continuing the recording.”

## 4:00–5:05 — Explain service identity and lockout

Show the `service_token` and `verify_service_token` functions in
`services/common.py`, then the lockout logic in `services/accounts/app.py`.
Show source code only; do not open local secret files.

“Payments authenticates its internal ownership request with a service JWT.
Accounts checks the signature, issuer, audience, subject, role, token identifier
and lifetime. The token lasts no more than sixty seconds. An unauthorized role
is rejected even when its token has a valid signature.

After five invalid service tokens from the same direct peer within the configured
five-minute window, subsequent requests receive HTTP 429. This guard is local to
one process and resets on restart. It is not a distributed lockout system.

There are also limits to this design: the services share an HS256 signing key,
internal traffic uses HTTP, and a token can be replayed until it expires. The
token identifier alone does not prevent replay.”

## 5:05–6:15 — Show Linux hardening

Run `bash scripts/demo-checks.sh hardening`. Point to each field.

“Each API runs as user ID 10001. CapEff is zero, showing that the process has no
effective Linux capabilities. NoNewPrivs is one, and Seccomp is two, confirming
that privilege escalation is restricted and syscall filtering is active.

The deployment also uses a read-only root filesystem and resource limits. The
accounts and payments services have been checked with the custom seccomp
allow-list. Its first live run identified missing process-group calls required
by the init process; the profile was corrected and the services then became
healthy.

The AppArmor line is the actual active label. If it says docker-default, the
default policy is enforced. It does not prove the custom minibank-api policy.
That custom profile remains pending until it is loaded and tested on the host.”

If the custom profile is subsequently verified, update this paragraph to match
the actual label and evidence before recording.

## 6:15–7:10 — Show database separation

Run `bash scripts/demo-checks.sh permissions`.

“These checks use each service's own mounted database credential. Authentication
can read the user table. Accounts cannot modify account balances. Payments has
the permissions needed to update balances and insert transaction records.

The checks assert the expected grants rather than printing passwords or database
connection strings. Separate service networks and the absence of a published
database port provide additional isolation, while the application still performs
its own authorization checks.”

## 7:10–8:35 — Show logs and the monitoring alert

Open `http://127.0.0.1:5601/app/dashboards#/view/minibank-security`. Select a time
range covering the relevant events and refresh. Show the failure, transfer and
threshold-alert tables. Then run `bash scripts/demo-checks.sh monitoring`.

“Application audit events include a timestamp, service, event type, status,
route and direct peer address. Verified browser identity is included when
available. JSON encoding escapes control characters to preserve one event per
log line.

Events go to standard output and are also queued for Elasticsearch. The bounded
queue prevents an unavailable monitoring service from blocking banking requests.
The Elasticsearch copy can be lost during outages or queue overflow; delivery
is not guaranteed.

The small classroom detector checks for at least five authentication failures
per direct peer within five minutes. The alert table contains an observed
threshold alert. This is a custom threshold detector, rather than a configured
Elastic Security detection rule. Requests through the gateway share its direct
peer address in application logs. The terminal counts confirm that the backend
contains events and alerts.”

Do not claim a new alert has just fired unless its timestamp proves that. Use a
time range that includes the genuine recorded events. The existing counts may
increase; they are not fixed acceptance values.

## 8:35–9:15 — Show engineering checks and the report

Show the genuine DevSecOps output and open
`output/pdf/minibank-verification-report.pdf`.

“The engineering checks include Bandit, a dependency audit, Ruff, a strict type
check of the domain module and a YARA source heuristic. These checks passed in
the verification run. Their scope matters: the type check covers the domain
module, and the YARA heuristic is not a complete malware detector.

The report describes the implemented controls, observed results and remaining
limits. A passing scan is useful evidence, but it is not a proof that the system
has no vulnerabilities.”

## 9:15–9:45 — Close with the actual completion status

Return to STATUS.md.

“The secured bank, its service authentication, transaction controls, container
restrictions and monitoring pipeline have been demonstrated. The full original
blueprint is not complete. The runnable vulnerable baseline and its before/after
evidence are absent, and custom AppArmor enforcement still needs host
verification. This recording documents the current secured implementation
without claiming those missing results. Thank you.”
