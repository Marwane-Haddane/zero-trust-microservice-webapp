import time
from uuid import uuid4

import jwt
import pytest
from fastapi import HTTPException

from services.common import ISSUER, SERVICE_AUDIENCE, service_token, verify_service_token

KEY = "a" * 64


@pytest.fixture(autouse=True)
def signing_key(monkeypatch):
    monkeypatch.setattr("services.common.secret", lambda name: KEY)


def signed(**overrides):
    now = int(time.time())
    claims = {"iss": ISSUER, "aud": SERVICE_AUDIENCE, "sub": "payments",
              "role": "payments-service", "iat": now, "exp": now + 60,
              "jti": str(uuid4())}
    claims.update(overrides)
    return "Bearer " + jwt.encode(claims, KEY, algorithm="HS256")


def test_service_token_accepted():
    assert verify_service_token("Bearer " + service_token()).subject == "payments"


@pytest.mark.parametrize("header", ["", "Bearer invalid", signed(aud="other"),
                                  signed(exp=int(time.time()) - 1),
                                  signed(exp=int(time.time()) + 120), signed(jti="bad")])
def test_invalid_tokens_rejected(header):
    with pytest.raises(HTTPException) as exc:
        verify_service_token(header)
    assert exc.value.status_code == 401


def test_wrong_role_denied():
    with pytest.raises(HTTPException) as exc:
        verify_service_token(signed(role="auditor"))
    assert exc.value.status_code == 403
