import os
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import text

from services.common import (
    COOKIE,
    ISSUER,
    application,
    audit,
    database,
    same_origin,
    secret,
    session,
)

app = application("authentication", "bank_auth")
hasher = PasswordHasher(time_cost=3, memory_cost=19456, parallelism=1)
dummy_hash = hasher.hash(os.urandom(24))


class Login(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


@app.post("/api/login", dependencies=[Depends(same_origin)])
def login(body: Login, response: Response):
    with database("bank_auth").connect() as connection:
        row = connection.execute(text("""
            SELECT id, password_hash, role FROM bank.users WHERE username = :name
        """), {"name": body.username}).mappings().first()
    try:
        hasher.verify(row["password_hash"] if row else dummy_hash, body.password)
    except VerifyMismatchError:
        row = None
    if not row:
        audit("login_denied")
        raise HTTPException(401, "Invalid credentials")
    now = datetime.now(UTC)
    ttl = 900
    token = jwt.encode({"iss": ISSUER, "aud": "bank-web", "sub": str(row["id"]),
                        "role": row["role"], "iat": now, "exp": now + timedelta(seconds=ttl)},
                       secret("jwt.key"), algorithm="RS256")
    response.set_cookie(COOKIE, token, max_age=ttl, secure=True, httponly=True,
                        samesite="strict", path="/")
    audit("login_success", user=str(row["id"]))
    return {"role": row["role"]}


@app.post("/api/logout", dependencies=[Depends(same_origin)])
def logout(response: Response):
    response.delete_cookie(COOKIE, secure=True, httponly=True, samesite="strict", path="/")
    audit("logout")
    return {"status": "ok"}


@app.get("/api/session")
def current_session(claims=Depends(session)):
    return {"role": claims["role"]}
