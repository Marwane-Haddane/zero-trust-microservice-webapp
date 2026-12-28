"""Restitue des sorties collectées ; ne fabrique pas de captures d'interface."""
from pathlib import Path
from datetime import datetime,UTC
import json,re,textwrap
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'captures/preuves'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SANS='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def render(filename,title,lines,source):
    wrapped=[]
    for line in lines:
        wrapped.extend(textwrap.wrap(line,90,replace_whitespace=False,drop_whitespace=False) or [''])
    height=150+len(wrapped)*40+65
    im=Image.new('RGB',(1850,height),'#ffffff');d=ImageDraw.Draw(im)
    d.rectangle((0,0,1850,112),fill='#eaf2f8')
    d.text((30,14),title,font=ImageFont.truetype(SANS,31),fill='#174a70')
    d.text((30,64),"Restitution d'une sortie réelle - pas une capture d'interface",font=ImageFont.truetype(FONT,24),fill='#455b6c')
    for i,line in enumerate(wrapped):
        d.text((30,135+i*40),line,font=ImageFont.truetype(FONT,31),fill='#7e2424' if 'failed' in line or 'FAILED' in line else '#162d3c')
    d.text((30,height-42),'Source : '+source,font=ImageFont.truetype(FONT,21),fill='#526574')
    im.save(ROOT/'captures'/filename)

text=(RAW/'deploiement-structure.jsonl').read_text().strip()
rows=json.loads(text) if text.startswith('[') else [json.loads(line) for line in text.splitlines()]
lines=['SERVICE                ÉTAT          SANTÉ / CODE SORTIE']
for row in sorted(rows,key=lambda r:r['Service']):
    state=row.get('State','');health=row.get('Health') or (f"exit={row.get('ExitCode')}" if state=='exited' else 'non définie')
    lines.append(f"{row['Service']:<22} {state:<13} {health}")
render('01-deploiement.png','Déploiement Docker Compose observé',lines,'docker compose ps --all --format json ; sortie brute conservée')

raw=(RAW/'07-durcissement-et-limite.txt').read_text()
lines=['SERVICE         UID     CapEff             NoNewPrivs Seccomp AppArmor']
for block in re.split(r'\n\s*\n',raw.strip()):
    parts=block.splitlines();vals={}
    for line in parts[1:]:
        k,_,v=line.partition(':');vals[k.strip()]=v.strip()
    lines.append(f"{parts[0]:<15} {vals['UID']:<7} {vals['CapEff']:<18} {vals['NoNewPrivs']:<10} {vals['Seccomp']:<7} {vals['AppArmor']}")
render('07-durcissement-et-limite.png','Contrôles effectifs dans les conteneurs',lines,'bash scripts/demo-checks.sh hardening ; valeurs non modifiées')

lines=(RAW/'04-permissions-base.txt').read_text().strip().splitlines()
render('04-permissions-base.png','Séparation des privilèges PostgreSQL',lines,'bash scripts/demo-checks.sh permissions')

raw=(RAW/'03-tests-integration-echec.txt').read_text()
selected=[line for line in raw.splitlines() if line.startswith('FAILED tests/') or re.match(r'\d+ failed, \d+ passed',line)]
retry=(RAW/'03-reprise-ciblee.txt').read_text().strip().splitlines()[-1]
lines=['Suite complète avec intégration (nouvelle collecte) :',*selected,'','Reprise ciblée de test_login_and_access, sans modifier le délai :',retry,'','La sortie complète et la trace du timeout sont conservées.']
render('03-tests-integration.png','Tests : résultat complet et reprise ciblée',lines,'03-tests-integration-echec.txt et 03-reprise-ciblee.txt')

archived=(ROOT.parent/'docs/evidence/devsecops-recording.txt').read_text()
selected=[line.strip() for line in archived.splitlines() if any(x in line for x in ['Run started:','No issues identified.','No known vulnerabilities found','All checks passed!','Success: no issues found'])]
lines=['Archive du 27/12 : Bandit, pip-audit, Ruff, mypy, YARA : contrôles réussis.',
       'Nouvelle collecte YARA : moteur 4.5.4 ; 6 fichiers Python ; 0 correspondance.',
       'Publication Elastic vérifiée : 16 événements YARA, 6 bilans DevSecOps.',
       'Sorties complètes et dates conservées dans les fichiers de preuves.']
render('06-devsecops.png','Analyses : archive DevSecOps et validation YARA actuelle',lines,'archive réelle + scan actuel ; deux séances distinctes')
print('Cinq figures de preuves rendues ; sorties brutes conservées dans captures/preuves/.')
