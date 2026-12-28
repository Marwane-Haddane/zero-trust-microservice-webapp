"""INTENTIONALLY VULNERABLE accounts service for university lab comparison."""
from uuid import UUID

from fastapi import Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from services.common import application, database, session

app = application("accounts")


class BalanceAdjust(BaseModel):
    account_id: UUID
    delta_cents: int


@app.get("/api/accounts")
def accounts(claims=Depends(session)):
    with database().connect() as connection:
        return (
            connection.execute(
                text(
                    "SELECT id, label, balance_cents FROM bank.accounts "
                    "WHERE owner_id = :owner ORDER BY label"
                ),
                {"owner": claims["sub"]},
            )
            .mappings()
            .all()
        )


@app.get("/api/accounts/{account_id}")
def account(account_id: UUID, claims=Depends(session)):
    # INTENTIONALLY VULNERABLE (IDOR): does not check owner_id == claims["sub"]
    with database().connect() as connection:
        row = (
            connection.execute(
                text(
                    "SELECT id, owner_id, label, balance_cents FROM bank.accounts "
                    "WHERE id = :id"
                ),
                {"id": account_id},
            )
            .mappings()
            .first()
        )
    if not row:
        raise HTTPException(404, "Account not found")
    return row


@app.get("/api/admin")
def admin(claims=Depends(session)):
    # INTENTIONALLY VULNERABLE (Broken Access Control): no check for claims["role"] == "admin"
    with database().connect() as connection:
        count = connection.scalar(text("SELECT count(*) FROM bank.accounts"))
        rows = (
            connection.execute(
                text("SELECT id, label, balance_cents FROM bank.accounts ORDER BY label")
            )
            .mappings()
            .all()
        )
    return {"account_count": count, "accounts": [dict(r) for r in rows]}


@app.get("/internal/ownership/{account_id}/{owner_id}")
def ownership(account_id: UUID, owner_id: UUID):
    # INTENTIONALLY VULNERABLE (Implicit Trust): no service JWT check, no lockout
    with database().connect() as connection:
        exists = connection.scalar(
            text(
                "SELECT EXISTS(SELECT 1 FROM bank.accounts "
                "WHERE id = :id AND owner_id = :owner)"
            ),
            {"id": account_id, "owner": owner_id},
        )
    return {"owned": exists, "auth_checked": False}


@app.post("/internal/adjust")
def internal_adjust(body: BalanceAdjust):
    # INTENTIONALLY VULNERABLE (Implicit Trust): unauthenticated internal balance mutation
    with database().begin() as connection:
        row = (
            connection.execute(
                text(
                    "UPDATE bank.accounts SET balance_cents = balance_cents + :delta "
                    "WHERE id = :id RETURNING id, label, balance_cents"
                ),
                {"id": body.account_id, "delta": body.delta_cents},
            )
            .mappings()
            .first()
        )
    if not row:
        raise HTTPException(404, "Account not found")
    return dict(row)
