from uuid import UUID

from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy import text

from services.accounts.lockout import AttemptGuard
from services.common import application, audit, database, session, verify_service_token

app = application("accounts", "bank_accounts")
attempts = AttemptGuard()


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
def ownership(account_id: UUID, owner_id: UUID, request: Request, authorization: str = Header(default="")):
    source = request.client.host if request.client else "unknown"
    if attempts.blocked(source):
        audit("caller_locked", service="accounts", src_ip=source, http_status=429)
        raise HTTPException(429, "Too many authentication failures")
    try:
        verify_service_token(authorization)
    except HTTPException as error:
        if error.status_code == 401 and attempts.failed(source):
            audit("caller_locked", service="accounts", src_ip=source, http_status=429)
        raise
    attempts.succeeded(source)
    with database("bank_accounts").connect() as connection:
        exists = connection.scalar(text("""
            SELECT EXISTS(SELECT 1 FROM bank.accounts WHERE id = :id AND owner_id = :owner)
        """), {"id": account_id, "owner": owner_id})
    return {"owned": exists}
