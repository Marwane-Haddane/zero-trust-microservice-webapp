"""Run inside an API container, using only that service's mounted DB credential."""
import sys

from sqlalchemy import text

from services.common import database

role = sys.argv[1]
expected = {
    "bank_auth": (True, False, False),
    "bank_accounts": (False, False, False),
    "bank_payments": (False, True, True),
}[role]
with database(role).connect() as connection:
    grants = tuple(connection.execute(text("""
        SELECT has_table_privilege(current_user, 'bank.users', 'SELECT'),
               has_column_privilege(current_user, 'bank.accounts', 'balance_cents', 'UPDATE'),
               has_table_privilege(current_user, 'bank.payments', 'INSERT')
    """)).one())
assert grants == expected, (role, grants)
print(role, "permissions verified", grants)
