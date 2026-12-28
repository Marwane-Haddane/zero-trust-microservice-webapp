"""Publish YARA and DevSecOps metadata through the existing internal Elasticsearch container."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
path = (ROOT / sys.argv[1]).resolve()
if not path.is_relative_to(ROOT) or path.suffix != '.jsonl':
    raise SystemExit('Expected an event file inside this project')
allowed = {'@timestamp', 'event_id', 'scan_id', 'service', 'event_type', 'severity',
           'engine_version', 'scope', 'file', 'matched_rules', 'scan_outcome',
           'error_type', 'files_examined', 'matched_files', 'error_count', 'duration_ms', 'check_name', 'exit_code'}
events = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line]
if not events:
    raise SystemExit('No events to publish')
lines = []
for event in events:
    indexes = {'yara': 'minibank-yara', 'devsecops': 'minibank-devsecops'}
    if event.get('service') not in indexes or set(event) - allowed:
        raise SystemExit('Only approved security-check metadata is accepted')
    lines.extend([json.dumps({'index': {'_index': indexes[event['service']], '_id': event['event_id']}}),
                  json.dumps(event, ensure_ascii=True)])
siem_compose = ROOT.parent / 'siem' / 'compose.yaml'
command = ['docker', 'compose', '-f', str(siem_compose),
           'exec', '-T', 'elasticsearch', 'curl', '--fail', '--silent', '--show-error',
           '-H', 'Content-Type: application/x-ndjson', '-X', 'POST',
           'http://localhost:9200/_bulk?refresh=wait_for', '--data-binary', '@-']
result = subprocess.run(command, input='\n'.join(lines) + '\n', text=True,
                        capture_output=True, cwd=ROOT, timeout=90)
if result.returncode:
    print(result.stderr, file=sys.stderr)
    raise SystemExit(3)
response = json.loads(result.stdout)
if response.get('errors') or len(response.get('items', [])) != len(events):
    raise SystemExit('Elasticsearch rejected one or more documents; local events retained')
print(json.dumps({'indexed_events': len(events), 'scan_id': events[0]['scan_id'],
                  'index': indexes[events[0]['service']]}))
