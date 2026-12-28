# Technical journal and academic report

## Technical journal

| Phase | Work, decisions and verification | Screenshot to capture |
| --- | --- | --- |
| Environment | Ran `ip -br addr`, `ip route`, `free -h`, `df -h .`, `docker compose version`, and `docker info`. Saw NAT at 10.0.2.15 and no host-only interface. Preserved the original setup records and defaulted to the existing SSH route | Ubuntu interface inventory and VirtualBox SSH forwarding rule |
| App and database | Created a venv and installed pinned Python packages with pip. Implemented a shared API image and independent processes. Downloaded PostgreSQL and Nginx via `apt-get download` and used `dpkg-deb -x` for a disposable host-process test. Added `libpq5` to the temporary runtime after initdb reported a missing shared library. Applied migrations with `python -m migrations.run` | Account dashboard, migration output, service health |
| TLS and isolation | Ran `scripts/setup-lab.sh`, OpenSSL hostname verification and `docker compose config --quiet`. Used private CA and role-specific secrets. Used a loopback Nginx test configuration after Docker socket access and noninteractive sudo failed | Certificate details, clean config validation, and live container profile after startup |
| Tests | Ran pytest with disposable loopback PostgreSQL and Nginx. All 14 cases passed. Collected counts from structured audit JSON | Pytest summary and one redacted example per denial category |
| IDS and SIEM | Extracted the official Suricata package and needed shared libraries to temporary storage. Generated a synthetic PCAP from an SSL MemoryBIO and benign HTTP request, then replayed it with Suricata. The extracted default paths warned about system configuration and caching, so reran using packaged classification/reference/threshold files. Both EVE alerts fired. Prepared Wazuh configuration and deferred the stack for resource limits | Two EVE events, then Wazuh rule output when available |

The five architecture diagrams are in [Architecture](architecture.md). Use the
[demonstration checklist](demonstrations.md) to collect the remaining evidence.

## Plan proposé pour le rapport

1. **Introduction et problématique** — Objectifs pédagogiques, périmètre du laboratoire et données fictives.
2. **Modèle de menace et Zero Trust** — Frontières de confiance, identités, contrôle d’accès et moindre privilège.
3. **Architecture et réalisation** — Passerelle, microservices, rôles PostgreSQL et atomicité des virements.
4. **Authentification et PKI** — Argon2id, JWT, protection CSRF, chaîne de confiance, validation X.509 et flux TLS.
5. **Infrastructure et segmentation** — Réseaux Docker, configuration VirtualBox et contraintes de la machine virtuelle.
6. **Détection et journalisation** — Visibilité de Suricata sur TLS, logs applicatifs et intégration Wazuh.
7. **Protocole expérimental et résultats** — Cas nominaux, refus observés, preuves reproductibles et vérifications en attente.
8. **Limites et perspectives** — Confiance au niveau de l’hôte, durée de vie des sessions, mTLS et centralisation sur une VM distincte.
9. **Annexes** — Diagrammes, versions, commandes expurgées, captures et traces de validation.
