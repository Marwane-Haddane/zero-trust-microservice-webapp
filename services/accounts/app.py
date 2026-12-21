import secrets
from uuid import UUID

from fastapi import Depends, Header, HTTPException
from sqlalchemy import text

from services.common import application, audit, database, secret, session

app = application("accounts", "bank_accounts")


@app.get("/api/accounts")
def accounts(claims=Depends(session)):
    with database("bank_accounts").connect() as connection:
        return connection.execute(text("""
            SELECT id, label, balance_cents FROM bank.accounts WHERE owner_id = :owner
            ORDER BY label
        """), {"owner": claims["sub"]}).mappings().all()


@app.get("/api/accounts/{account_id}")
def account(account_id: UUID, claims=Depends(session)):
    with database("bank_accounts").connect() as connection:
        row = connection.execute(text("""
            SELECT id, label, balance_cents FROM bank.accounts WHERE id = :id AND owner_id = :owner
        """), {"id": account_id, "owner": claims["sub"]}).mappings().first()
    if not row:
        audit("account_denied", user=claims["sub"])
        raise HTTPException(404, "Account unavailable")
    return row


@app.get("/api/admin")
def admin(claims=Depends(session)):
    if claims["role"] != "admin":
        audit("admin_denied", user=claims["sub"])
        raise HTTPException(403, "Administrator access required")
    with database("bank_accounts").connect() as connection:
        count = connection.scalar(text("SELECT count(*) FROM bank.accounts"))
    audit("admin_access", user=claims["sub"])
    return {"account_count": count}


@app.get("/internal/ownership/{account_id}/{owner_id}")
def ownership(account_id: UUID, owner_id: UUID, authorization: str = Header(default="")):
    expected = ("Bearer " + secret("payments.service")).encode()
    if not secrets.compare_digest(authorization.encode(), expected):
        audit("service_auth_denied", service="accounts")
        raise HTTPException(401, "Service authentication required")
    with database("bank_accounts").connect() as connection:
        exists = connection.scalar(text("""
            SELECT EXISTS(SELECT 1 FROM bank.accounts WHERE id = :id AND owner_id = :owner)
        """), {"id": account_id, "owner": owner_id})
    return {"owned": exists}
