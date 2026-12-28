"""Shared HTTP, database and JWT policy for the three services."""
import json
import os
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from uuid import UUID, uuid4

import jwt
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

ISSUER = "zero-trust-bank"
COOKIE = "__Host-bank-session"
SERVICE_AUDIENCE = "bank-accounts"


def service_token():
    now = int(time.time())
    return jwt.encode({"iss": ISSUER, "aud": SERVICE_AUDIENCE, "sub": "payments",
                       "role": "payments-service", "iat": now, "exp": now + 60,
                       "jti": str(uuid4())}, secret("payments.service"), algorithm="HS256")


def verify_service_token(authorization: str):
    try:
        scheme, token = authorization.split(" ", 1)
        if scheme.lower() != "bearer":
            raise ValueError
        claims = jwt.decode(token, secret("payments.service"), algorithms=["HS256"],
                            audience=SERVICE_AUDIENCE, issuer=ISSUER,
                            options={"require": ["iss", "aud", "sub", "role", "iat", "exp", "jti"]})
        UUID(claims["jti"])
        if claims["sub"] != "payments" or claims["role"] != "payments-service":
            audit("service_auth_denied", reason="role")
            raise HTTPException(403, "Service access denied")
        if type(claims["exp"]) is not int or type(claims["iat"]) is not int:
            raise ValueError
        if not 0 < claims["exp"] - claims["iat"] <= 60:
            raise ValueError
        return claims
    except (jwt.InvalidTokenError, ValueError, TypeError, KeyError):
        audit("service_auth_denied", reason="invalid_token")
        raise HTTPException(401, "Service authentication required") from None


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
    print(json.dumps({"@timestamp": datetime.now(timezone.utc).isoformat(),
                      "event": event, **fields}, ensure_ascii=True), flush=True)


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
