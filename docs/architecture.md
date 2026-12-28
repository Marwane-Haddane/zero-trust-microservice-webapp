# Architecture

## Overall architecture

```mermaid
flowchart LR
    B[Browser] -->|HTTPS| G[Nginx gateway]
    G --> A[Authentication]
    G --> C[Accounts]
    G --> P[Payments]
    A --> D[(PostgreSQL)]
    C --> D
    P --> D
    P -->|Service credential and owner check| C
    M[One-shot SQL migrations] --> D
```

Services use a shared pinned Python build with distinct processes, credentials, mounts and networks. Authentication owns identity lookup and JWT issuance. Accounts handles balances, ownership and the administrator summary. Payments owns transfer validation, ledger writes and history. Amounts are integer cents. A transfer locks both rows in stable order, verifies the source owner again under the lock, and commits the debit, credit and ledger entry together.

## Authentication flow

```mermaid
sequenceDiagram
    participant B as Browser
    participant G as Nginx
    participant A as Authentication
    participant S as Accounts or Payments
    B->>G: Same-origin POST login over HTTPS
    G->>A: Forward login subject to rate limit
    A->>A: Verify Argon2id hash and sign JWT
    A-->>B: Secure HttpOnly SameSite cookie
    B->>G: Request with cookie
    G->>S: Forward request
    S->>S: Verify issuer, audience, lifetime and role
    S->>S: Check authorization and ownership
    S-->>B: Authorized result or error
```

## TLS

```mermaid
sequenceDiagram
    Browser->>Gateway: ClientHello, lab hostname and key share
    Gateway-->>Browser: ServerHello and TLS authentication
    Browser->>Browser: Validate chain, hostname and validity
    Browser-->>Gateway: Finished
    Browser->>Gateway: Encrypted HTTP requests
```

An X.509 certificate binds a public key to a name through a CA signature. The browser trusts a root CA through its local trust store and checks that the leaf certificate matches `bank.lab.test`, is current, and supports server authentication. During the handshake, the gateway proves possession of the server private key and both sides derive symmetric session keys. The CA private key signs certificates and stays outside all containers. The server private key stays at the gateway. In a TLS 1.3 capture the ClientHello can expose SNI when ECH is absent, and much of the rest of the handshake, including the certificate, is encrypted after ServerHello.

## Network segmentation

```mermaid
flowchart TB
    host[Windows localhost via SSH tunnel] --> guest[Ubuntu loopback ports 8443 and 8080]
    guest --> gw[Gateway on edge network]
    gw -->|auth_edge| auth[Auth]
    gw -->|accounts_edge| acc[Accounts]
    gw -->|payments_edge| pay[Payments]
    auth -->|auth_db| db[(Database)]
    acc -->|accounts_db| db
    pay -->|payments_db| db
    pay -->|ownership| acc
    mig[Migrations] -->|migration_db| db
```

## Monitoring, YARA and DevSecOps

```mermaid
flowchart LR
    A[FastAPI audit events] --> Q[Bounded queue]
    Q --> E[Elasticsearch]
    D[Threshold detector] --> E
    Y[YARA source scan] --> R[Local JSONL results]
    C[pytest / Bandit / pip-audit / Ruff / mypy] --> R
    R --> E
    E --> K[Kibana dashboard]
```

The verified monitoring stack is Elasticsearch and Kibana. YARA scans the
project's Python source files and publishes scan metadata; the DevSecOps runner
publishes summaries for pytest, Bandit, pip-audit, Ruff, mypy and YARA. Suricata
and Wazuh are not part of the implemented or demonstrated stack.
