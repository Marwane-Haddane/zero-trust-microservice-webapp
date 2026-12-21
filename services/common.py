"""Shared HTTP, database and JWT policy for the three services."""
import json
import os
from functools import lru_cache
from pathlib import Path
from uuid import UUID

import jwt
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

ISSUER = "zero-trust-bank"
COOKIE = "__Host-bank-session"


@lru_cache
def secret(name):
    return (Path(os.getenv("BANK_SECRETS", "/run/bank")) / name).read_text().strip()


@lru_cache
def database(role):
    url = URL.create("postgresql+psycopg", username=role, password=secret(role + ".password"),
                     host=os.getenv("DB_HOST", "db"), port=int(os.getenv("DB_PORT", "5432")),
                     database="bank")
    return create_engine(url, pool_size=3, max_overflow=1, pool_pre_ping=True,
                         hide_parameters=True, connect_args={"connect_timeout": 3})


def audit(event, **fields):
    print(json.dumps({"event": event, **fields}), flush=True)


def application(name, role=None):
    app = FastAPI(title=name, docs_url=None, redoc_url=None, openapi_url=None)

    @app.exception_handler(RequestValidationError)
    async def invalid(_request, _error):
        audit("invalid_input", service=name)
        return JSONResponse({"detail": "Invalid request"}, status_code=422)

    @app.exception_handler(SQLAlchemyError)
    async def unavailable(_request, _error):
        audit("database_error", service=name)
        return JSONResponse({"detail": "Service unavailable"}, status_code=503)

    @app.get("/health")
    def health():
        if role:
            with database(role).connect() as connection:
                connection.execute(text("SELECT 1"))
        return {"status": "ok", "service": name}

    return app


def session(request: Request):
    try:
        claims = jwt.decode(request.cookies.get(COOKIE, ""), secret("jwt.pub"),
                            algorithms=["RS256"], audience="bank-web", issuer=ISSUER,
                            options={"require": ["sub", "iat", "exp", "role"]})
        UUID(claims["sub"])
        if claims["role"] not in {"customer", "admin"}:
            raise ValueError
        return claims
    except (jwt.InvalidTokenError, ValueError, TypeError) as error:
        audit("session_denied", reason=type(error).__name__)
        raise HTTPException(401, "Authentication required") from None


def same_origin(request: Request):
    if request.headers.get("origin") != os.environ["BANK_ORIGIN"]:
        audit("origin_denied")
        raise HTTPException(403, "Origin denied")
