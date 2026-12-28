# Captures et preuves du rapport

La checklist adaptée au script de cinq minutes est dans
[`../docs/screenshots-five-minute.md`](../docs/screenshots-five-minute.md). Elle
indique le moment de capture, le nom exact du PNG et le cadrage à garder.

Enregistrer les sept captures authentiques dans `captures/` :

- `01-deploiement.png` — état des services Docker Compose ;
- `02-virement-interface.png` — interface après le virement fictif ;
- `03-tests-integration.png` — commande et bilan complet des tests ;
- `04-permissions-base.png` — vérification des rôles PostgreSQL ;
- `05-kibana-evenements-alerte.png` — événements et alerte Kibana horodatés ;
- `06-devsecops.png` — résultats DevSecOps réels, avec date de collecte ;
- `07-durcissement-et-limite.png` — UID, CapEff, NoNewPrivs, Seccomp et label AppArmor.

Les cadres du PDF restent des placeholders jusqu'à la présence d'un PNG au nom
attendu. La source LaTeX inclut automatiquement un PNG correspondant pendant la
compilation et laisse les autres placeholders en place. Les images de
`captures/restitutions/` sont des restitutions d'éléments de preuve, pas des
captures d'écran, et ne sont pas chargées dans les figures du rapport.

## Capture authentique et confidentialité

Utiliser l'outil de capture du système, pas une restitution redessinée. Garder
la commande, les résultats et les horodatages lisibles. Ne pas effacer les
échecs, les tests ignorés, ni une politique de sécurité différente de celle
annoncée. Ne pas inclure les mots de passe, clés privées, cookies ou autres
secrets. Pour éviter le pointeur dans l'image, le déplacer vers une zone vide ou
activer l'option de masquage du pointeur du logiciel d'enregistrement.
