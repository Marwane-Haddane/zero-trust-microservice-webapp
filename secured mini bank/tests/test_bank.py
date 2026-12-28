"""Bounded integration and authorization tests against a disposable lab database."""
import os
import socket
import ssl
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import httpx
import jwt
import pytest
from pydantic import ValidationError
from sqlalchemy import text

from services.common import COOKIE, database, secret
from services.payments.app import Transfer

ORIGIN = "https://bank.lab.test:8443"
ALICE = "20000000-0000-4000-8000-000000000001"
BOB = "20000000-0000-4000-8000-000000000002"
SECRETS = Path(os.getenv("BANK_SECRETS", "secrets"))


@pytest.mark.parametrize("amount", [0, -1, 1000001, 1.2, "10", True])
def test_transfer_validation(amount):
    with pytest.raises(ValidationError):
        Transfer(source=ALICE, destination=BOB, cents=amount)


@pytest.fixture(scope="module")
def lab():
    if os.getenv("BANK_INTEGRATION") != "1":
        pytest.skip("Enable BANK_INTEGRATION=1 for the disposable local lab")
    with pytest.MonkeyPatch.context() as patch:
        real_lookup = socket.getaddrinfo

        def loopback(host, *args, **kwargs):
            return real_lookup("127.0.0.1" if host == "bank.lab.test" else host, *args, **kwargs)

        patch.setattr(socket, "getaddrinfo", loopback)
        context = ssl.create_default_context(cafile=str(SECRETS / "ca.crt"))
        with httpx.Client(base_url=ORIGIN, verify=context, trust_env=False, timeout=5,
                          headers={"Origin": ORIGIN}) as client:
            yield client


def sign_in(lab, username):
    lab.cookies.clear()
    response = lab.post("/api/login", json={"username": username, "password": secret(username + ".password")})
    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert all(part in cookie for part in ("httponly", "secure", "samesite=strict", "path=/"))
    return response.json()


def test_tls_gateway(lab):
    with pytest.raises(httpx.ConnectError, match="CERTIFICATE_VERIFY_FAILED"):
        httpx.get(ORIGIN, trust_env=False, timeout=3)
    home = lab.get("/")
    assert home.status_code == 200
    assert "Zero Trust Bank" in home.text
    assert home.headers["x-content-type-options"] == "nosniff"
    redirect = lab.get("http://bank.lab.test:8080/")
    assert redirect.status_code == 308
    assert redirect.headers["location"] == ORIGIN + "/"
    assert lab.get("/internal/ownership/" + ALICE + "/" + BOB).status_code == 404


def test_login_and_access(lab):
    assert lab.get("/api/accounts").status_code == 401
    for username in ("alice", "O'Connor"):
        response = lab.post("/api/login", json={"username": username, "password": "fictional-invalid"})
        assert response.status_code == 401
    assert sign_in(lab, "alice") == {"role": "customer"}
    assert [row["id"] for row in lab.get("/api/accounts").json()] == [ALICE]
    assert lab.get("/api/accounts/" + ALICE).status_code == 200
    assert lab.get("/api/accounts/" + BOB).status_code == 404
    assert lab.get("/api/admin").status_code == 403
    assert lab.post("/api/logout", headers={"Origin": "https://example.invalid"}).status_code == 403
    assert lab.post("/api/logout").status_code == 200
    assert lab.get("/api/session").status_code == 401
    time.sleep(1)
    assert sign_in(lab, "admin") == {"role": "admin"}
    assert lab.get("/api/admin").json() == {"account_count": 2}
    lab.cookies.clear()


def test_expired_session(lab):
    now = datetime.now(UTC)
    expired = jwt.encode({
        "iss": "zero-trust-bank", "aud": "bank-web", "sub": str(uuid4()), "role": "customer",
        "iat": now - timedelta(minutes=20), "exp": now - timedelta(minutes=1)
    }, secret("jwt.key"), algorithm="RS256")
    lab.cookies.set(COOKIE, expired, domain="bank.lab.test", path="/")
    try:
        assert lab.get("/api/session").status_code == 401
    finally:
        lab.cookies.clear()


def test_payment_and_ownership(lab):
    time.sleep(1)
    sign_in(lab, "alice")
    sender = lab.get("/api/accounts/" + ALICE).json()["balance_cents"]
    assert lab.post("/api/payments", json={"source": BOB, "destination": ALICE, "cents": 1}).status_code == 404
    assert lab.post("/api/payments", json={"source": ALICE, "destination": BOB, "cents": -1}).status_code == 422
    assert lab.post("/api/payments", json={"source": ALICE, "destination": BOB, "cents": 1000000}).status_code == 409
    payment = lab.post("/api/payments", json={"source": ALICE, "destination": BOB, "cents": 1})
    assert payment.status_code == 201
    assert lab.get("/api/accounts/" + ALICE).json()["balance_cents"] == sender - 1
    assert payment.json()["id"] in {record["id"] for record in lab.get("/api/payments").json()}


def test_cross_origin_transfer_is_rejected_without_balance_change(lab):
    time.sleep(1)
    sign_in(lab, "alice")
    before = lab.get("/api/accounts/" + ALICE).json()["balance_cents"]
    forged = lab.post("/api/payments", headers={"Origin": "https://attacker.example"}, json={
        "source": ALICE, "destination": BOB, "cents": 1
    })
    assert forged.status_code == 403
    assert lab.get("/api/accounts/" + ALICE).json()["balance_cents"] == before
    sign_in(lab, "bob")
    assert payment.json()["id"] in {record["id"] for record in lab.get("/api/payments").json()}


def test_bounded_rate_limit(lab):
    time.sleep(2)
    statuses = [lab.post("/api/login", json={}).status_code for _ in range(8)]
    assert 422 in statuses and 429 in statuses


@pytest.mark.parametrize(("role", "users", "balance", "payments"), [
    ("bank_auth", True, False, False),
    ("bank_accounts", False, False, False),
    ("bank_payments", False, True, True),
])
def test_database_permissions(role, users, balance, payments):
    if os.getenv("BANK_DB_TESTS") != "1":
        pytest.skip("Enable BANK_DB_TESTS=1 for a local PostgreSQL fixture")
    with database(role).connect() as connection:
        grants = connection.execute(text("""
            SELECT has_table_privilege(current_user, 'bank.users', 'SELECT'),
                   has_column_privilege(current_user, 'bank.accounts', 'balance_cents', 'UPDATE'),
                   has_table_privilege(current_user, 'bank.payments', 'INSERT')
        """)).one()
    assert tuple(grants) == (users, balance, payments)
