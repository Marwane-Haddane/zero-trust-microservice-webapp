import os
from uuid import UUID

import httpx
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from services.common import application, audit, database, same_origin, service_token, session
from services.domain import Compte

app = application("payments", "bank_payments")


class Transfer(BaseModel):
    source: UUID
    destination: UUID
    cents: int = Field(strict=True, gt=0, le=1_000_000)


@app.get("/api/payments")
def history(claims=Depends(session)):
    with database("bank_payments").connect() as connection:
        return connection.execute(text("""
            SELECT p.id, p.source, p.destination, p.cents, p.created_at
            FROM bank.payments p
            JOIN bank.accounts s ON s.id = p.source
            JOIN bank.accounts d ON d.id = p.destination
            WHERE s.owner_id = :owner OR d.owner_id = :owner
            ORDER BY p.created_at DESC LIMIT 100
        """), {"owner": claims["sub"]}).mappings().all()


@app.post("/api/payments", dependencies=[Depends(same_origin)], status_code=201)
def transfer(body: Transfer, claims=Depends(session)):
    if body.source == body.destination:
        raise HTTPException(422, "Select two different accounts")
    owner = claims["sub"]
    base = os.getenv("ACCOUNTS_URL", "http://accounts:8000")
    try:
        result = httpx.get(f"{base}/internal/ownership/{body.source}/{owner}",
                           headers={"Authorization": "Bearer " + service_token()},
                           timeout=3, trust_env=False)
        result.raise_for_status()
    except httpx.HTTPError:
        audit("service_call_failed", service="accounts")
        raise HTTPException(503, "Ownership service unavailable") from None
    if not result.json()["owned"]:
        audit("transfer_denied", user=owner)
        raise HTTPException(404, "Account unavailable")

    with database("bank_payments").begin() as connection:
        accounts = connection.execute(text("""
            SELECT id, owner_id, balance_cents FROM bank.accounts
            WHERE id IN (:source, :destination) ORDER BY id FOR UPDATE
        """), body.model_dump()).mappings()
        locked = {row["id"]: row for row in accounts}
        source = locked.get(body.source)
        if not source or str(source["owner_id"]) != owner or body.destination not in locked:
            raise HTTPException(404, "Account unavailable")
        try:
            Compte(source["balance_cents"]).debit(body.cents)
        except ValueError:
            audit("transfer_insufficient_funds", user=owner)
            raise HTTPException(409, "Insufficient funds") from None
        connection.execute(text("""
            UPDATE bank.accounts SET balance_cents = balance_cents +
              CASE WHEN id = :source THEN -:cents ELSE :cents END
            WHERE id IN (:source, :destination)
        """), body.model_dump())
        payment_id = connection.scalar(text("""
            INSERT INTO bank.payments (source, destination, cents)
            VALUES (:source, :destination, :cents) RETURNING id
        """), body.model_dump())
    audit("transfer_success", user=owner, payment=str(payment_id))
    return {"id": payment_id}
