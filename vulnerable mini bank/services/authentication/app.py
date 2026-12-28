"""INTENTIONALLY VULNERABLE authentication service for university lab comparison."""
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy import text

from services.common import COOKIE, JWT_SECRET, application, database, session

app = application("authentication")


class Login(BaseModel):
    username: str
    password: str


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

    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": str(row["id"]),
            "username": row["username"],
            "role": row["role"],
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
