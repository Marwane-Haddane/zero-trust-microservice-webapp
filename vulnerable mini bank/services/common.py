"""Shared helpers for the INTENTIONALLY VULNERABLE MiniBank baseline.

DO NOT deploy outside an isolated university lab.
Weaknesses demonstrated vs. secured mini bank:
- Hardcoded weak HS256 JWT secret ("secret123")
- Single shared PostgreSQL superuser ("postgres") for all services
- No Origin / CSRF validation
- No service-to-service JWT verification
- OpenAPI / Swagger docs exposed
- Basic HTTP request logs forwarded to the shared Elastic SIEM for comparison
"""
import json
import os
import queue
import threading
from datetime import UTC, datetime
from functools import lru_cache

import jwt
import httpx
from fastapi import FastAPI, HTTPException, Request
from sqlalchemy import URL, create_engine, text

COOKIE = "bank_session"
# INTENTIONALLY VULNERABLE: hardcoded weak symmetric secret
JWT_SECRET = os.getenv("VULN_JWT_SECRET", "secret123")
_events: queue.Queue = queue.Queue(maxsize=128)
_publisher_started = False
_publisher_lock = threading.Lock()


def _publisher(url: str):
    with httpx.Client(timeout=2, trust_env=False) as client:
        while True:
            event = _events.get()
            try:
                client.post(url, json=event)
            except httpx.HTTPError:
                pass
            finally:
                _events.task_done()


def audit(event: str, **fields):
    global _publisher_started
    record = {
        "@timestamp": datetime.now(UTC).isoformat(),
        "event": event,
        "event_type": event,
        "app": "vulnerable",
        "service": os.getenv("BANK_SERVICE", "vulnerable"),
        "severity": "INFO",
        **fields,
    }
    print(json.dumps(record), flush=True)
    url = os.getenv("BANK_AUDIT_URL")
    if url:
        with _publisher_lock:
            if not _publisher_started:
                threading.Thread(
                    target=_publisher,
                    args=(url,),
                    name="vulnerable-elastic-publisher",
                    daemon=True,
                ).start()
                _publisher_started = True
        try:
            _events.put_nowait(record)
        except queue.Full:
            pass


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

    @app.middleware("http")
    async def audit_requests(request: Request, call_next):
        response = await call_next(request)
        if request.url.path != "/health":
            audit(
                "http_request",
                service=f"vulnerable-{name}",
                endpoint=request.url.path,
                method=request.method,
                http_status=response.status_code,
                src_ip=request.client.host if request.client else None,
            )
        return response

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
