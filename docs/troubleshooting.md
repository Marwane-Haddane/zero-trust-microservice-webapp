# Setup and remediation journal

## Docker rejected a tmpfs mount

- Before: Container creation failed with `invalid mount path: 'gid=999' mount path must be absolute`. Compose split the comma-delimited mount options.
- Remediation: Use long-form `type: tmpfs` mounts with explicit absolute targets, sizes and permissions.
- After: Validate with `docker compose config --quiet` and retry `docker compose up -d --wait`. PostgreSQL and the gateway reached healthy state in the lab.

## The browser could not open the bank

- Before: The browser could not resolve `bank.lab.test`. A local HTTPS request using an explicit hostname mapping returned HTTP 200.
- Remediation: Add the lab hostname to the browser machine's hosts file. For a browser on the Windows host, use the loopback SSH tunnel from the [setup guide](setup.md). Trust the lab CA on the dedicated test machine after checking its fingerprint.
- After: A trusted Ubuntu client received HTTP 200. Record a Windows-side test separately.

## Documenting a security control

Use a fictional account and record the preconditions, HTTP status, relevant
audit event, remediation in code or configuration, and the result of the
same check after the change. Example controls include account ownership,
login rate limiting, and certificate trust. The [demonstration checklist](demonstrations.md)
lists reproducible tests and distinguishes completed checks from pending ones.
