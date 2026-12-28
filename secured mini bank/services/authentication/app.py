import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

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


class Register(BaseModel):
    username: str = Field(min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9._-]+$")
    password: str = Field(min_length=8, max_length=128)
    account_label: str = Field(default="Personal Checking", min_length=1, max_length=64)


def _issue_session(response: Response, user_id: str, role: str):
    now = datetime.now(UTC)
    ttl = 900
    token = jwt.encode(
        {"iss": ISSUER, "aud": "bank-web", "sub": user_id,
         "role": role, "iat": now, "exp": now + timedelta(seconds=ttl)},
        secret("jwt.key"),
        algorithm="RS256",
    )
    response.set_cookie(COOKIE, token, max_age=ttl, secure=True, httponly=True,
                        samesite="strict", path="/")


@app.post("/api/register", dependencies=[Depends(same_origin)], status_code=201)
def register(body: Register, response: Response):
    user_id = uuid4()
    account_id = uuid4()
    password_hash = hasher.hash(body.password)
    try:
        with database("bank_auth").begin() as connection:
            connection.execute(text("""
                INSERT INTO bank.users (id, username, password_hash, role)
                VALUES (:id, :username, :password_hash, 'customer')
            """), {"id": user_id, "username": body.username, "password_hash": password_hash})
            connection.execute(text("""
                INSERT INTO bank.accounts (id, owner_id, label, balance_cents)
                VALUES (:id, :owner_id, :label, :balance)
            """), {"id": account_id, "owner_id": user_id, "label": body.account_label.strip(),
                   "balance": 100_000})
    except IntegrityError:
        audit("register_denied", reason="duplicate_username")
        raise HTTPException(409, "Username is already taken") from None
    _issue_session(response, str(user_id), "customer")
    audit("register_success", user=str(user_id))
    return {"role": "customer", "account_id": str(account_id)}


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
    _issue_session(response, str(row["id"]), row["role"])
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
