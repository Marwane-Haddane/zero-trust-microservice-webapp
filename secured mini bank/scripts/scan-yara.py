"""Scan local application sources and optionally save metadata-only audit events."""
import argparse
import json
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import yara

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--events-file', help='JSONL output path inside the project')
    args = parser.parse_args()
    output = None
    if args.events_file:
        output = (ROOT / args.events_file).resolve()
        if not output.is_relative_to(ROOT) or output.suffix != '.jsonl':
            parser.error('Event output must be a .jsonl file inside the project')
        if output.exists():
            parser.error('Choose a new event filename to preserve earlier scan evidence')
        output.parent.mkdir(parents=True, exist_ok=True)
    scan_id = str(uuid4())
    events = []

    def emit(event_type, severity='INFO', **fields):
        event = {'@timestamp': datetime.now(UTC).isoformat(), 'event_id': str(uuid4()),
                 'scan_id': scan_id, 'service': 'yara', 'event_type': event_type,
                 'severity': severity, 'engine_version': yara.__version__, **fields}
        events.append(event)
        print(json.dumps(event, ensure_ascii=True), flush=True)

    started = time.monotonic()
    emit('yara_scan_started', scope='services/**/*.py')
    examined = matched = errors = 0
    try:
        rules = yara.compile(filepath=str(ROOT / 'security/yara_rules/suspicious_python.yar'))
        for path in sorted((ROOT / 'services').rglob('*.py')):
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT / 'services'):
                continue
            examined += 1
            try:
                matches = [str(match) for match in rules.match(str(path), timeout=10)]
                matched += bool(matches)
                emit('yara_file_result', 'HIGH' if matches else 'INFO',
                     file=str(path.relative_to(ROOT)), matched_rules=matches,
                     scan_outcome='match' if matches else 'clean')
            except (yara.Error, OSError) as error:
                errors += 1
                emit('yara_scan_error', 'ERROR', file=str(path.relative_to(ROOT)),
                     error_type=type(error).__name__, scan_outcome='error')
    except (yara.Error, OSError) as error:
        errors += 1
        emit('yara_scan_error', 'ERROR', error_type=type(error).__name__, scan_outcome='error')
    outcome = 'error' if errors else 'match' if matched else 'clean'
    emit('yara_scan_completed', 'ERROR' if errors else 'HIGH' if matched else 'INFO',
         scan_outcome=outcome, files_examined=examined, matched_files=matched,
         error_count=errors, duration_ms=round((time.monotonic() - started) * 1000))
    if output:
        with output.open('x', encoding='utf-8') as stream:
            for event in events:
                stream.write(json.dumps(event, ensure_ascii=True) + '\n')
    return 2 if errors else 1 if matched else 0


if __name__ == '__main__':
    raise SystemExit(main())
