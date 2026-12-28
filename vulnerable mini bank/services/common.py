"""Shared helpers for the INTENTIONALLY VULNERABLE MiniBank baseline.

DO NOT deploy outside an isolated university lab.
Weaknesses demonstrated vs. secured mini bank:
- Hardcoded weak HS256 JWT secret ("secret123")
- Single shared PostgreSQL superuser ("postgres") for all services
- No Origin / CSRF validation
- No service-to-service JWT verification
- OpenAPI / Swagger docs exposed
- Plaintext stderr/stdout logging with no structured security audit
"""
import os
from functools import lru_cache

import jwt
from fastapi import FastAPI, HTTPException, Request
from sqlalchemy import URL, create_engine, text

COOKIE = "bank_session"
# INTENTIONALLY VULNERABLE: hardcoded weak symmetric secret
JWT_SECRET = os.getenv("VULN_JWT_SECRET", "secret123")


@lru_cache
def database():
    # INTENTIONALLY VULNERABLE: every service connects as the postgres superuser
    url = URL.create(
        "postgresql+psycopg",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "bank"),
    )
    return create_engine(url, pool_size=3, max_overflow=2, pool_pre_ping=True)


def application(name: str) -> FastAPI:
    # INTENTIONALLY VULNERABLE: Swagger / OpenAPI exposed publicly
    app = FastAPI(title=f"Vulnerable MiniBank - {name}")

    @app.get("/health")
    def health():
        with database().connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "service": name, "mode": "vulnerable"}

    return app


def session(request: Request) -> dict:
    token = request.cookies.get(COOKIE, "")
    if not token:
        raise HTTPException(401, "Authentication required")
    try:
        # INTENTIONALLY VULNERABLE: weak HS256 secret, no iss/aud/exp enforcement
        return jwt.decode(
            token,
            JWT_SECRET,
            algorithms=["HS256"],
            options={"verify_exp": False},
        )
    except jwt.InvalidTokenError as error:
        raise HTTPException(401, f"Invalid session: {error}") from None
