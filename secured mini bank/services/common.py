"""Shared HTTP, database and JWT policy for the three services."""
import json
import os
import queue
import threading
import time
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple
from uuid import UUID, uuid4

import httpx
import jwt
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

ISSUER = "zero-trust-bank"
COOKIE = "__Host-bank-session"
SERVICE_AUDIENCE = "bank-accounts"
_audit_queue = queue.Queue(maxsize=256)
_audit_started = False
_audit_lock = threading.Lock()


class ServiceClaims(NamedTuple):
    subject: str
    role: str
    token_id: str
    issued_at: int
    expires_at: int


def _audit_worker(url):
    with httpx.Client(timeout=2, trust_env=False) as client:
        while True:
            event = _audit_queue.get()
            try:
                client.post(url, json=event).raise_for_status()
            except httpx.HTTPError:
                pass  # The event has already been recorded on stdout.
            finally:
                _audit_queue.task_done()


def _queue_audit(event):
    global _audit_started
    url = os.getenv("BANK_AUDIT_URL")
    if not url:
        return
    with _audit_lock:
        if not _audit_started:
            threading.Thread(target=_audit_worker, args=(url,), daemon=True).start()
            _audit_started = True
    try:
        _audit_queue.put_nowait(event)
    except queue.Full:
        pass  # The event has already been recorded on stdout.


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
        return ServiceClaims(claims["sub"], claims["role"], claims["jti"],
                             claims["iat"], claims["exp"])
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
    record = {"@timestamp": datetime.now(UTC).isoformat(),
              "app": "secured",
              "event_type": event, "event": event,
              "severity": "CRITICAL" if event == "caller_locked" else "INFO",
              "caller_sub": None, "caller_role": None, "src_ip": None,
              "endpoint": None, "http_status": None, "reason": None,
              "service": os.getenv("BANK_SERVICE", "unknown"), **fields}
    print(json.dumps(record, ensure_ascii=True), flush=True)
    _queue_audit(record)


def application(name, role=None):
    app = FastAPI(title=name, docs_url=None, redoc_url=None, openapi_url=None)

    @app.middleware("http")
    async def security_events(request, call_next):
        response = await call_next(request)
        if request.url.path != "/health":
            event = {401: "auth_failed", 403: "rbac_denied", 422: "input_rejected",
                     201: "transfer_ok"}.get(response.status_code, "request_complete")
            route = request.scope.get("route")
            audit(event, service=name,
                  severity="HIGH" if response.status_code in (401, 403) else "INFO",
                  src_ip=request.client.host if request.client else None,
                  endpoint=getattr(route, "path", "unmatched"),
                  http_status=response.status_code,
                  caller_sub=getattr(request.state, "caller_sub", None),
                  caller_role=getattr(request.state, "caller_role", None))
        return response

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
        request.state.caller_sub = claims["sub"]
        request.state.caller_role = claims["role"]
        return claims
    except (jwt.InvalidTokenError, ValueError, TypeError) as error:
        audit("session_denied", reason=type(error).__name__)
        raise HTTPException(401, "Authentication required") from None


def same_origin(request: Request):
    origin = request.headers.get("origin")
    if origin != os.environ["BANK_ORIGIN"]:
        audit(
            "origin_denied",
            severity="HIGH",
            endpoint=request.url.path,
            http_status=403,
            src_ip=request.client.host if request.client else None,
            reason=f"Origin mismatch: {origin or 'missing'}",
        )
        raise HTTPException(403, "Origin denied")
