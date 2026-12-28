# Captures et preuves dans le rapport

## Mise à jour de la collecte

Les figures 01, 03, 04, 06 et 07 sont maintenant présentes. Ce sont des
**restitutions documentaires de sorties réelles**, et non des captures d'écran
de terminal ou d'interface. Les originaux sont dans `captures/preuves/`.
La figure 03 conserve le résultat récent : 32 réussites, 3 tests ignorés et
1 timeout ; la reprise ciblée a réussi sans modifier le délai.
Les figures d'interface 02 et 05 restent manquantes : l'accès navigateur local
a été refusé par la porte d'autorisation. Elles ne sont pas simulées.

Les schémas dans `schemas/` distinguent le réseau observé de la liaison Kali
non vérifiée, et la supervision de l'analyse YARA hors ligne.

La liste ci-dessous explique comment produire de vraies captures d'écran
complémentaires lorsqu'un accès d'interface sera disponible.


Toutes les captures sont à produire sur votre propre laboratoire. Les cadres
du PDF indiquent leur emplacement. Les résultats doivent rester authentiques :
ne pas masquer un échec, un test ignoré ou une politique différente de celle
annoncée. Recadrer uniquement les éléments sans intérêt et les informations
privées ; ne pas modifier les valeurs de résultat.

## Répartition par partie et par page

| Page | Partie | Capture à mettre |
| --- | --- | --- |
| 1 | Résumé / Abstract et présentation | Aucune : garder un résumé lisible. |
| 2 | Introduction et état de l'art | Aucune : utiliser les références NIST, RFC et OWASP citées. |
| 3 | Architecture générale | `01-deploiement.png` : état des conteneurs et ports. Le schéma d'architecture est déjà dessiné en LaTeX. |
| 4 | Architecture de sécurité et transaction | `02-virement-interface.png` : virement fictif réussi, solde et historique. |
| 5 | Résultats fonctionnels et base | `03-tests-integration.png` et `04-permissions-base.png`. |
| 6 | Résultats de supervision et DevSecOps | `05-kibana-evenements-alerte.png` et `06-devsecops.png`. |
| 7 | Limitations et discussion | `07-durcissement-et-limite.png` : valeurs Linux et politique AppArmor réellement active. |
| 8 | Améliorations futures, conclusion et références | Aucune : ne pas transformer une amélioration proposée en fausse preuve. |

## 01 — Déploiement

Depuis le dossier sécurisé :

```bash
bash scripts/demo-checks.sh status
```

Enregistrer `captures/01-deploiement.png`. Conserver les noms, états et ports
visibles. Les API doivent apparaître saines et la migration terminée avec le
code zéro. Ne pas ouvrir les variables d'environnement ou le contenu des secrets.

## 02 — Interface et transaction

Ouvrir `https://bank.lab.test:8443`, se connecter avec un compte fictif et effectuer
un virement de 0,01 USD vers le compte
`20000000-0000-4000-8000-000000000002`. Enregistrer la vue après succès dans
`captures/02-virement-interface.png`, avec l'historique et le solde lisibles.
Préparer le mot de passe avant la capture et ne pas afficher les outils contenant
les cookies ou jetons de session.

## 03 — Tests avec intégration

Préparer l'environnement de développement selon le README du projet, puis :

```bash
bash scripts/demo-checks.sh tests
```

Enregistrer `captures/03-tests-integration.png`. Montrer la commande et le bilan
complet. La séance documentée donnait **33 passed, 3 skipped**. Une sortie
**28 passed, 8 skipped** correspond à la suite sans intégration et ne doit pas
être présentée comme cette même séance. Si les valeurs changent, mettre à jour
le texte après analyse ; ne pas retoucher la capture.

## 04 — Permissions PostgreSQL

```bash
bash scripts/demo-checks.sh permissions
```

Enregistrer `captures/04-permissions-base.png`. Garder les trois lignes de rôles
et les triplets de privilèges. Le contrôle ne doit pas montrer les mots de passe.

## 05 — Kibana et alerte

Ouvrir `http://127.0.0.1:5601/app/dashboards#/view/minibank-security`.
Choisir une période couvrant les événements réels, puis actualiser. Enregistrer
`captures/05-kibana-evenements-alerte.png` : cadrer des événements et la table
d'alertes avec leurs dates. Déplier ou agrandir les panneaux si les informations
ne sont pas lisibles. Le nombre de documents peut augmenter avec les essais.

Une ancienne alerte reste une preuve de la séance correspondante ; elle ne
prouve pas qu'une nouvelle alerte vient de se déclencher. Les compteurs peuvent
être consultés avec `bash scripts/demo-checks.sh monitoring`.

## 06 — DevSecOps

Le fichier `docs/evidence/devsecops-recording.txt` contient une sortie réellement
collectée. Ouvrir son extrait pertinent dans un terminal ou un éditeur, puis
enregistrer `captures/06-devsecops.png`. Montrer les résultats d'audit, lint,
typage et YARA sans faire passer l'extrait pour une couverture totale du code.
La date de la séance figure dans la sortie Bandit ; la préciser dans la légende
si l'extrait affiché ne la contient pas.

Pour une nouvelle séance, utiliser le script DevSecOps avec les dépendances de
développement installées. Conserver les sorties et mettre à jour le rapport
si des résultats diffèrent.

## 07 — Durcissement et limite AppArmor

```bash
bash scripts/demo-checks.sh hardening
```

Enregistrer `captures/07-durcissement-et-limite.png`. Montrer UID, CapEff,
NoNewPrivs, Seccomp et l'étiquette AppArmor. La dernière lecture observée indiquait
`docker-default (enforce)` : ce résultat prouve la politique Docker par défaut,
pas l'application de `minibank-api`. Après chargement du profil personnalisé,
il faudra également vérifier les fonctions métier avant de réviser la conclusion.

## Qualité et confidentialité

Utiliser des captures PNG nettes, des caractères suffisamment grands et un
cadrage centré sur la preuve. Ne pas capturer les mots de passe, les fichiers
du dossier secrets, les cookies, les clés, les notifications ou d'autres fenêtres
personnelles. Après insertion, lire les figures dans le PDF à taille normale.
