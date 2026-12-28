CREATE SCHEMA IF NOT EXISTS bank;

-- INTENTIONALLY VULNERABLE: plaintext passwords, no role constraints, no balance CHECK
CREATE TABLE bank.users (
    id uuid PRIMARY KEY,
    username text UNIQUE NOT NULL,
    password text NOT NULL,
    role text NOT NULL
);

CREATE TABLE bank.accounts (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL REFERENCES bank.users(id),
    label text NOT NULL,
    balance_cents bigint NOT NULL
);

CREATE TABLE bank.payments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source uuid NOT NULL REFERENCES bank.accounts(id),
    destination uuid NOT NULL REFERENCES bank.accounts(id),
    cents integer NOT NULL,
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);
