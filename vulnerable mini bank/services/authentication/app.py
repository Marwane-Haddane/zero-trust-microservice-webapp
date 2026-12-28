"""INTENTIONALLY VULNERABLE authentication service for university lab comparison."""
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from services.common import COOKIE, JWT_SECRET, application, database, session

app = application("authentication")


class Login(BaseModel):
    username: str
    password: str


class Register(BaseModel):
    username: str
    password: str
    account_label: str = "Personal Checking"


def _set_insecure_cookie(response: Response, user_id: str, username: str, role: str):
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": user_id,
            "username": username,
            "role": role,
            "iat": now,
            "exp": now + timedelta(days=30),
        },
        JWT_SECRET,
        algorithm="HS256",
    )
    # INTENTIONALLY VULNERABLE: no Secure, no HttpOnly, no SameSite protection
    response.set_cookie(
        COOKIE,
        token,
        max_age=30 * 86400,
        secure=False,
        httponly=False,
        samesite=None,
        path="/",
    )


@app.post("/api/register", status_code=201)
def register(body: Register, response: Response):
    user_id = uuid4()
    account_id = uuid4()
    try:
        with database().begin() as connection:
            # INTENTIONALLY VULNERABLE: stores password in plaintext
            connection.execute(
                text(
                    "INSERT INTO bank.users (id, username, password, role) "
                    "VALUES (:id, :username, :password, 'customer')"
                ),
                {"id": user_id, "username": body.username.strip(), "password": body.password},
            )
            connection.execute(
                text(
                    "INSERT INTO bank.accounts (id, owner_id, label, balance_cents) "
                    "VALUES (:id, :owner_id, :label, 100000)"
                ),
                {
                    "id": account_id,
                    "owner_id": user_id,
                    "label": (body.account_label or "Personal Checking").strip(),
                },
            )
    except IntegrityError:
        raise HTTPException(409, "Username already exists") from None

    _set_insecure_cookie(response, str(user_id), body.username.strip(), "customer")
    return {"role": "customer", "username": body.username.strip(), "account_id": str(account_id)}


@app.post("/api/login")
def login(body: Login, response: Response):
    # INTENTIONALLY VULNERABLE: SQL Injection via string interpolation + plaintext passwords
    query = (
        "SELECT id, username, role FROM bank.users "
        f"WHERE username = '{body.username}' AND password = '{body.password}'"
    )
    with database().connect() as connection:
        row = connection.execute(text(query)).mappings().first()
    if not row:
        raise HTTPException(401, "Invalid username or password")

    _set_insecure_cookie(response, str(row["id"]), row["username"], row["role"])
    return {"role": row["role"], "username": row["username"]}


@app.post("/api/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE, path="/")
    return {"status": "ok"}


@app.get("/api/session")
def current_session(claims=Depends(session)):
    return {
        "sub": claims["sub"],
        "username": claims.get("username"),
        "role": claims["role"],
    }
