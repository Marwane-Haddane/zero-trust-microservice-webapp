"""Initialize the INTENTIONALLY VULNERABLE MiniBank database with plaintext demo accounts."""
import os
from pathlib import Path

import psycopg

USERS = (
    ("10000000-0000-4000-8000-000000000001", "alice", "alice123", "customer"),
    ("10000000-0000-4000-8000-000000000002", "bob", "bob123", "customer"),
    ("10000000-0000-4000-8000-000000000003", "admin", "admin123", "admin"),
)

ACCOUNTS = (
    ("20000000-0000-4000-8000-000000000001", "10000000-0000-4000-8000-000000000001", "Alice Checking", 100_000),
    ("20000000-0000-4000-8000-000000000002", "10000000-0000-4000-8000-000000000002", "Bob Checking", 100_000),
)


def migrate(connection):
    connection.execute(
        "CREATE TABLE IF NOT EXISTS public.bank_migrations (version text PRIMARY KEY)"
    )
    for path in sorted(Path(__file__).parent.glob("[0-9]*.sql")):
        if connection.execute(
            "SELECT 1 FROM public.bank_migrations WHERE version = %s", (path.name,)
        ).fetchone():
            continue
        connection.execute(path.read_text())
        if path.name == "001.sql":
            for user in USERS:
                connection.execute(
                    "INSERT INTO bank.users (id, username, password, role) VALUES (%s, %s, %s, %s)",
                    user,
                )
            for account in ACCOUNTS:
                connection.execute(
                    "INSERT INTO bank.accounts (id, owner_id, label, balance_cents) VALUES (%s, %s, %s, %s)",
                    account,
                )
        connection.execute(
            "INSERT INTO public.bank_migrations (version) VALUES (%s)", (path.name,)
        )
        print(f"Applied vulnerable migration {path.name}", flush=True)


if __name__ == "__main__":
    with psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "bank"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        connect_timeout=5,
    ) as connection:
        migrate(connection)
