# Five-minute defensive demonstration

1. Explain the conceptual baseline using the adjacent folder's BASELINE.md.
   State that baseline compromise evidence has not been collected.
2. If needed, run `./scripts/show-demo-login.sh` in a private terminal, then
   open the secured dashboard through the lab HTTPS gateway and log in as Alice.
   Do not include credentials in screenshots.
3. Show account access, transaction history and a legitimate transfer using
   disposable demo funds. Explain that ownership is checked under row locks.
4. Present the automated authentication and authorization test output. The unit
   tests cover invalid service tokens, wrong roles, expiration and temporary
   lockout. Run `bash scripts/demo-checks.sh csrf` to show a cross-origin request
   rejected with HTTP 403 and verify that Alice's source balance stays unchanged.
   This models a forged cross-site form request; an image alone sends a GET and
   cannot submit this transfer endpoint.
5. Show the capability and seccomp output from `bash scripts/demo-checks.sh hardening`. If the
   custom AppArmor profile has been loaded and tested, show its actual live label;
   otherwise label that verification as pending.
6. Open the imported MiniBank Security dashboard in Kibana and refresh the time
   range. Confirm that its event tables contain the real lab events before
   presenting the monitoring pipeline as verified.
7. Show the DevSecOps results and explain their limits. The YARA rule is a source
   heuristic; the domain mypy check covers one module; dependency audit results
   reflect the vulnerability database at the time of the scan.

The complete startup with optional monitoring and seccomp uses
`docker compose -f compose.yaml -f compose.siem.yaml -f compose.seccomp.yaml up -d`.
Use the AppArmor overlay only after loading its host profile. Keep real customer
data out of this classroom lab.
