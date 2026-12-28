# Recording the current secured MiniBank

This recording demonstrates the verified secured application. The full PDF plan
is incomplete: the vulnerable folder is conceptual documentation, custom AppArmor
enforcement is pending, and there is no completed defense slide deck. Do not
describe this as an executed before/after exploit demonstration.

## Prepare before recording

- Use your existing screen recorder, capture one browser/terminal area and enable
  microphone audio. Make a ten-second test recording and play it back first.
- Use 1080p if your screen supports it, enlarge terminal text and set browser zoom
  to a readable size. Close unrelated tabs and notifications.
- Open the bank at `https://bank.lab.test:8443` using its local CA and hostname
  setup. Resolve any hostname or certificate issues before recording; do not
  disable certificate verification as your demonstration of TLS.
- Prepare Alice's locally generated demo password privately, before capture.
  Never display the secrets directory, passwords, cookies or token values.
- If you do not remember that password, run `./scripts/show-demo-login.sh` in a
  private terminal before recording. It prints the locally generated `alice`
  password; the password is not stored in Git or displayed by the app.
- Open Kibana at `http://127.0.0.1:5601/app/dashboards#/view/minibank-security`.
  Set the time range to include the demonstration, such as Last 1 hour, and click
  Refresh. Older events disappear when the time range moves past them.
- In a terminal, change to the secured folder. If using this session's temporary
  tools, set `PYTHON=/home/marwane/zero-trust-bank/.venv/bin/python` and
  `PYTHONPATH=/tmp/minibank-complete-tools` with `export` before recording. For a
  persistent setup, install requirements-dev.txt in your own virtual environment.
- The tests make a one-cent transfer between disposable lab accounts. Run them
  only against this lab. A migration container showing Exited (0) is expected.

## Five-minute screen and narration script

For screenshot timing, exact PNG filenames and save locations matching the
report, use [`screenshots-five-minute.md`](screenshots-five-minute.md).

| Time | Show / action | Suggested narration |
| --- | --- | --- |
| 0:00–0:30 | Project folders and architecture | “MiniBank is a fictional banking lab. This recording demonstrates the secured implementation. The adjacent baseline folder describes the risk of trusting network location, but contains no executed exploit proof.” |
| 0:30–1:20 | Bank UI: sign in as Alice; show account and history; send USD 0.01 to recipient `20000000-0000-4000-8000-000000000002` | “The gateway uses HTTPS. A secure HttpOnly cookie identifies the user. Transfers verify ownership and commit both balance changes and history in one database transaction.” |
| 1:20–2:10 | Run `bash scripts/demo-checks.sh csrf`, then show `bash scripts/demo-checks.sh tests` | “The transfer endpoint requires the exact bank Origin. The cross-origin attempt receives 403 and the source balance stays unchanged. The browser cookie is also HttpOnly and SameSite Strict. This makes a request initiated by another site, including one embedded in a page or image flow, unable to complete a transfer.” |
| 2:10–2:40 | Run `bash scripts/demo-checks.sh permissions` | “The services use separate database roles; authentication reads user records, accounts cannot update balances, and payments has the ledger permissions it needs.” |
| 2:40–3:15 | Run `bash scripts/demo-checks.sh hardening` | “The APIs run as UID 10001, have zero effective capabilities, and use no-new-privileges and seccomp filtering. The live AppArmor label identifies the actual policy.” |
| 3:15–4:15 | Refresh Kibana dashboard; show authentication failures, successful transfer events and threshold alert | “JSON audit events are sent through a bounded background queue. A small classroom detector creates an alert after at least five authentication failures per direct peer in five minutes. This is a custom threshold detector, not a deployed Elastic Security rule.” |
| 4:15–4:45 | Run `bash scripts/demo-checks.sh monitoring`; show report or prior DevSecOps output | “The backend counts confirm stored events and alerts. Bandit, dependency audit, lint, the domain type check and the YARA heuristic scan passed during verification.” |
| 4:45–5:00 | Return to overview / status | “The secured bank and monitoring flow are verified. Remaining course deliverables include custom AppArmor enforcement, the runnable baseline requirement and final before/after presentation evidence.” |

Prepare authentic DevSecOps output before recording if the online dependency
audit is too slow to fit the timeline. Say when that output was produced. Do not
substitute a hand-written success message for a real tool result.

For an 8–10 minute recording, spend the extra time explaining the transaction,
JWT claims, lockout limits and monitoring fallback. The five-minute table is a
target; rehearse once and keep the actual results visible long enough to read.

## Fresh monitoring evidence

The integration tests generate authentication rejection and successful-transfer
events, but may not produce five failures within the same five-minute window.
Do not promise a fresh threshold alert from a single test run. Existing alerts
remain visible when the dashboard time range includes their timestamps. If the
alert table is empty, inspect that time range and the detector logs before
recording; describe only the results that are actually on screen.
