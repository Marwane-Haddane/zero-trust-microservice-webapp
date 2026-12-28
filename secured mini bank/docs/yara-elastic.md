# YARA et DevSecOps dans Elasticsearch

## Données réellement collectées

- `minibank-yara` : début de scan, résultat par fichier et bilan de fin de scan.
  Un résultat sans correspondance est enregistré comme `clean`, pas comme une
  détection de logiciel malveillant. Les erreurs de compilation ou de lecture
  sont enregistrées comme erreurs, avec un code de sortie non nul.
- `minibank-devsecops` : résultat de commande pour pytest, Bandit, pip-audit,
  Ruff, mypy et YARA. `passed` signifie un code retour nul ; cela ne signifie
  pas que tous les tests d'intégration ont été exécutés ou que tout le code est
  couvert. Les résultats détaillés restent dans la sortie locale du contrôle.

Les métadonnées comprennent identifiant de séance, date, moteur, chemin relatif,
règles correspondantes et compteurs selon l'événement. Aucun contenu de fichier,
mot de passe ou jeton n'est envoyé par ces exporteurs.

## Utilisation

Depuis le dossier sécurisé, avec requirements-dev.txt installé dans l'environnement
Python et la supervision démarrée :

```bash
PYTHON=.venv/bin/python bash scripts/run-yara-siem.sh
BANK_SIEM_RESULTS=1 PYTHON=.venv/bin/python bash scripts/run-devsecops.sh
```

Adapter PYTHON à l'environnement réellement utilisé. Dans la séance de construction,
les outils temporaires sont fournis via PYTHONPATH et le Python de la VM.

Le premier script effectue un scan et publie ses événements. Le second exécute
les contrôles, publie YARA et les six bilans de commande. Sans BANK_SIEM_RESULTS=1,
le contrôle DevSecOps continue à fonctionner localement sans publication.

Les fichiers JSONL sont conservés dans `reports/yara/` et `reports/devsecops/`.
Si l'indexation échoue, la commande retourne un échec et conserve les preuves.
Une republication du même fichier utilise les mêmes identifiants et n'ajoute
pas de doublons pour ces événements :

```bash
.venv/bin/python scripts/publish-yara-events.py reports/yara/NOM-DU-FICHIER.jsonl
```

## Lecture dans Kibana

Le tableau MiniBank Security contient les panneaux :

- YARA — synthèse des scans ;
- YARA — résultats par fichier ;
- DevSecOps — résultats des contrôles.

Choisir une plage de temps comprenant la date du scan et actualiser. Dans Discover,
la vue `minibank-*` accepte les filtres `service:yara` et `service:devsecops`.
Le programme d'import des objets met à jour le tableau ; il ne constitue pas une
capture d'écran de l'interface.

La collecte est déclenchée par commande, pas par une surveillance continue de
tous les fichiers de la VM. YARA examine uniquement les sources Python sous
`services/` avec la règle fournie. Les fichiers de configuration Suricata/Wazuh
ne sont pas une preuve d'une ingestion active de ces outils.
