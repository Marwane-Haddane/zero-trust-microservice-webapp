"""Apply numbered SQL migrations once, atomically, and initialize fictional users."""
from pathlib import Path

import psycopg
from argon2 import PasswordHasher
from psycopg import sql

from services.common import database, secret

CUSTOMERS = (
    ("alice", "customer", "10000000-0000-4000-8000-000000000001"),
    ("bob", "customer", "10000000-0000-4000-8000-000000000002"),
    ("admin", "admin", "10000000-0000-4000-8000-000000000003"),
)


def migrate(connection):
    connection.execute("SELECT pg_advisory_xact_lock(445102)")
    connection.execute("REVOKE ALL ON DATABASE bank FROM PUBLIC")
    connection.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
    for role in ("bank_auth", "bank_accounts", "bank_payments"):
        if not connection.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (role,)).fetchone():
            connection.execute(sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                sql.Identifier(role), sql.Literal(secret(role + ".password"))))
        connection.execute(sql.SQL("GRANT CONNECT ON DATABASE bank TO {}").format(sql.Identifier(role)))

    connection.execute("CREATE TABLE IF NOT EXISTS public.bank_migrations (version text PRIMARY KEY)")
    for path in sorted(Path(__file__).parent.glob("[0-9]*.sql")):
        if connection.execute("SELECT 1 FROM public.bank_migrations WHERE version = %s",
                              (path.name,)).fetchone():
            continue
        connection.execute(path.read_text())
        if path.name == "001.sql":
            hasher = PasswordHasher(time_cost=3, memory_cost=19456, parallelism=1)
            for index, (name, role, owner) in enumerate(CUSTOMERS, 1):
                connection.execute("INSERT INTO bank.users VALUES (%s, %s, %s, %s)",
                                   (owner, name, hasher.hash(secret(name + ".password")), role))
                if role == "customer":
                    connection.execute("INSERT INTO bank.accounts VALUES (%s, %s, %s, %s)",
                                       (f"20000000-0000-4000-8000-{index:012d}", owner,
                                        name.title() + " Checking", 100_000))
        connection.execute("INSERT INTO public.bank_migrations VALUES (%s)", (path.name,))
        print(f"Applied {path.name}", flush=True)


if __name__ == "__main__":
    url = database("postgres").url
    try:
        with psycopg.connect(host=url.host, port=url.port, dbname=url.database,
                             user=url.username, password=url.password, connect_timeout=5) as connection:
            migrate(connection)
    except psycopg.Error as error:
        raise SystemExit(f"Migration failed ({type(error).__name__}, SQLSTATE {error.sqlstate})") from None
