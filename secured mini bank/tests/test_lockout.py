from fastapi.testclient import TestClient

from services.accounts.lockout import AttemptGuard


def test_lockout_expiry_and_reset():
    now = [100.0]
    guard = AttemptGuard(limit=5, window=60, clock=lambda: now[0])
    for _ in range(4):
        assert not guard.failed("client")
        assert not guard.blocked("client")
    assert guard.failed("client")
    assert guard.blocked("client")
    assert not guard.blocked("other")
    now[0] += 60
    assert not guard.blocked("client")
    guard.failed("client")
    guard.succeeded("client")
    assert not guard.blocked("client")


def test_capacity_is_bounded():
    guard = AttemptGuard(capacity=2)
    for source in ("one", "two", "three"):
        guard.failed(source)
    assert len(guard.entries) == 2


def test_endpoint_locks_after_five_invalid_tokens(monkeypatch):
    from services.accounts import app as accounts
    monkeypatch.setattr(accounts, "attempts", AttemptGuard())
    monkeypatch.setattr("services.common.secret", lambda name: "a" * 64)
    client = TestClient(accounts.app)
    url = "/internal/ownership/20000000-0000-4000-8000-000000000001/20000000-0000-4000-8000-000000000002"
    assert [client.get(url).status_code for _ in range(5)] == [401] * 5
    assert client.get(url).status_code == 429
