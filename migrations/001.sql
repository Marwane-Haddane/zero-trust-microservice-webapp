CREATE SCHEMA bank;
CREATE TABLE bank.users (
    id uuid PRIMARY KEY,
    username text UNIQUE NOT NULL,
    password_hash text NOT NULL,
    role text NOT NULL CHECK (role IN ('customer', 'admin'))
);
CREATE TABLE bank.accounts (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL REFERENCES bank.users(id),
    label text NOT NULL,
    balance_cents bigint NOT NULL CHECK (balance_cents >= 0)
);
CREATE INDEX accounts_owner_idx ON bank.accounts(owner_id);
CREATE TABLE bank.payments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source uuid NOT NULL REFERENCES bank.accounts(id),
    destination uuid NOT NULL REFERENCES bank.accounts(id),
    cents integer NOT NULL CHECK (cents BETWEEN 1 AND 1000000),
    created_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (source <> destination)
);
GRANT USAGE ON SCHEMA bank TO bank_auth, bank_accounts, bank_payments;
GRANT SELECT ON bank.users TO bank_auth;
GRANT SELECT ON bank.accounts TO bank_accounts, bank_payments;
GRANT UPDATE (balance_cents) ON bank.accounts TO bank_payments;
GRANT SELECT, INSERT ON bank.payments TO bank_payments;
