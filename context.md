# Zero Trust Microservice Webapp — Project Context

## Project overview

This is a university cybersecurity lab that models a small fictional bank. It uses a lightweight browser dashboard, three Python FastAPI services for authentication, accounts, and payments, PostgreSQL for customer and transaction data, and Nginx as the HTTPS gateway.

## Work completed

The Docker Compose deployment has run successfully. The lab includes:

- A browser dashboard with login, account balances, transaction history, transfers, and an administrator view.
- Authentication using Argon2 password hashes and short-lived JWTs in secure HttpOnly cookies.
- Role checks, account ownership checks, payment validation, and parameterized database queries.
- Separate PostgreSQL roles, private service networks, and no published database port.
- Nginx TLS termination, security headers, HTTP redirect, reverse proxy routes, and login rate limiting.
- Locally generated TLS certificates. The CA and private keys are generated on the lab machine and ignored by Git.
- Suricata lab rules and sample Wazuh log collection and detection configuration.

The public GitHub repository is:

https://github.com/Marwane-Haddane/zero-trust-microservice-webapp

The initial code and configuration block is published. Markdown documentation and screenshot evidence are being written locally and will be published later, one block at a time. Kubernetes manifests are a future block.

## Verification completed

- Docker Compose configuration validated, and the deployed PostgreSQL, API services, migration job, and Nginx gateway reached the expected states.
- Local HTTPS access and dashboard assets returned successfully with the lab CA.
- Automated tests passed against local services, including authentication, authorization, ownership, payment validation, TLS, rate limiting, and database permissions.
- Suricata's two lab rules fired in an offline synthetic packet capture.

## Remaining work

- Write project documentation and add screenshots from the user's own demonstrations.
- Confirm access from Windows using the SSH tunnel, hostname mapping, and trusted lab CA.
- Capture live Suricata traffic on the correct lab interface and collect EVE JSON evidence.
- Wazuh integration is prepared but not fully deployed or verified. Enroll an agent, connect it to a Wazuh manager, and verify a real alert. The current Ubuntu VM has limited resources, so a separate Wazuh VM is recommended if the host can support it.
- Build a Kubernetes version as a separate, incremental project block after reviewing the Compose deployment.
- Optionally add YARA file scanning and TheHive/Cortex incident response after the basic SIEM alert flow is demonstrated.

## Working approach

Continue one project block at a time. Explain the purpose of each file and configuration as it is built, and verify each block before moving on. Keep screenshots, credentials, private keys, and machine-specific setup details out of public commits. Publish a block to GitHub only when the user asks to publish that block.
