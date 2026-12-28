# Zero Trust Microservice Webapp — Project Context

## Project overview

This university lab models a fictional bank with a browser dashboard, FastAPI authentication, accounts and payments services, PostgreSQL, and an Nginx HTTPS gateway.

## Implemented security and monitoring

- Argon2 password hashes, short-lived signed sessions in Secure/HttpOnly/SameSite cookies, role and ownership checks, input validation, and atomic transfers.
- A separate short-lived service JWT for the payments-to-accounts ownership check.
- Separate PostgreSQL service roles, private Docker networks, TLS at the gateway, and hardened API containers.
- Elasticsearch and Kibana for application audit events and a classroom authentication threshold detector.
- On-demand YARA source scanning and DevSecOps summaries for pytest, Bandit, pip-audit, Ruff, mypy and YARA. YARA scan metadata is sent to Elasticsearch; source contents are not.

Suricata and Wazuh configuration files were removed because they are not part of the implemented or demonstrated stack. The monitoring path to present is Elasticsearch/Kibana + YARA + DevSecOps.

## Remaining limitations

- The `vulnerable mini bank` folder contains a runnable baseline; its operation and comparison results require independent verification.
- Custom AppArmor enforcement and the Kali-to-Ubuntu network link have not been confirmed live.
- The user still needs to capture genuine UI and Kibana screenshots for the report.
- The original plan is not complete; do not describe the project as a finished before/after exploitation comparison.
