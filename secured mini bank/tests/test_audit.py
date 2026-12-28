import json
import queue

from services import common


def test_audit_is_json_and_survives_full_queue(monkeypatch, capsys):
    pending = queue.Queue(maxsize=1)
    pending.put_nowait({"previous": True})
    monkeypatch.setattr(common, "_audit_queue", pending)
    monkeypatch.setattr(common, "_audit_started", True)
    monkeypatch.setenv("BANK_AUDIT_URL", "http://unavailable.invalid")
    common.audit("input_rejected", reason="bad\r\nvalue")
    raw = capsys.readouterr().out
    assert len(raw.splitlines()) == 1
    record = json.loads(raw)
    assert record["event_type"] == "input_rejected"
    assert record["reason"] == "bad\r\nvalue"
    assert pending.qsize() == 1
