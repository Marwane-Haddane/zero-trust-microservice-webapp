import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/scan-yara.py'
RULE = SCRIPT.parents[1] / 'security/yara_rules/suspicious_python.yar'


@pytest.mark.parametrize(('content', 'broken_rule', 'expected', 'outcome'), [
    ('value = 1\n', False, 0, 'clean'),
    ('# harmless rule test: b64decode exec(\n', False, 1, 'match'),
    ('value = 1\n', True, 2, 'error'),
])
def test_scan_reports_clean_findings_and_errors(tmp_path, monkeypatch, content,
                                               broken_rule, expected, outcome):
    spec = importlib.util.spec_from_file_location('yara_scan_test_module', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = tmp_path
    (tmp_path / 'services').mkdir()
    (tmp_path / 'services/sample.py').write_text(content, encoding='utf-8')
    rules = tmp_path / 'security/yara_rules'
    rules.mkdir(parents=True)
    (rules / 'suspicious_python.yar').write_text(
        'invalid rule' if broken_rule else RULE.read_text(), encoding='utf-8')
    monkeypatch.setattr(sys, 'argv', ['scan-yara.py', '--events-file', 'reports/test.jsonl'])
    assert module.main() == expected
    events = [json.loads(line) for line in (tmp_path / 'reports/test.jsonl').read_text().splitlines()]
    assert events[-1]['event_type'] == 'yara_scan_completed'
    assert events[-1]['scan_outcome'] == outcome
    assert all(event['service'] == 'yara' for event in events)
    assert all('content' not in event for event in events)
