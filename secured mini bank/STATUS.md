# Implementation and verification status

## Implemented

- Separate secured Compose project, image name, networks and database volume.
- Existing secure browser sessions, authorization, ownership checks, parameterized
  SQL and atomic PostgreSQL transfers retained.
- Short-lived service JWTs with required claims, a strict payments-service role,
  validated lifetime and immutable NamedTuple return values.
- Bounded process-local invalid-token guard, five failures in a five-minute window.
- Integer-cent Compte domain invariants used under payment row locks; property tests.
- JSON audit schema, route/status events and optional bounded Elastic delivery.
- Elastic/Kibana overlay and dashboard import artifact.
- Optional custom seccomp allow-list, AppArmor profile and Compose overlay.
- Pinned development dependencies; DevSecOps script; YARA heuristic scanner.
- Report draft, host verification guide and non-destructive host verification script.

## Observed local results

- Python suite with integration enabled: 33 passed, 3 database tests skipped; one upstream
  TestClient deprecation warning. Includes Hypothesis money-conservation tests.
- Ruff: passed after resolving import ordering and exception chaining.
- Combined base, SIEM and hardening Compose configuration: valid.

## Additional live verification

- Docker access is working.
- Base bank healthy; live HTTPS/session/ownership/payment/rate-limit tests passed.
- All three PostgreSQL role grant checks passed inside their service containers.
- Custom seccomp corrected for init process groups; both APIs healthy with the profile.
- Bandit, pip-audit, Ruff, strict domain mypy and YARA checks passed.
- Elastic and Kibana running; seven saved objects imported successfully.
- Ten audit documents and one authentication-threshold alert observed in Elasticsearch.
- Seven-page technical verification PDF generated and visually reviewed.
- Recording guide and read-only demonstration commands prepared.

## Blocked or incomplete

- AppArmor syntax passed; custom profile host loading and enforcement still pending.
  Sudo remains blocked by this session's no-new-privileges restriction.
- The technical report does not include executed baseline compromise evidence.
- A completed defense slide deck and the recorded demo have not been produced.
- The adjacent vulnerable folder contains baseline documentation only; no runnable
  vulnerable application or exploit workflow is supplied.

These remaining items prevent claiming completion of the PDF plan. Existing
parent application files and the secured copy are independent; this status applies
only to the secured folder.

## Nouvelle collecte du 28 décembre 2026

- Suite complète : 32 réussites, 3 tests ignorés, 1 échec par ReadTimeout à cinq secondes.
- Reprise ciblée du test concerné : 1 réussite sans changer le délai.
- Cet essai ne remplace pas une nouvelle validation complète sans échec.
- Inventaire et privilèges recollectés ; YARA 4.5.4 a examiné six fichiers, sans correspondance.
- Interface enp0s8 déconnectée, sans IPv4 ; liaison Kali non confirmée.

## Centralisation YARA / DevSecOps vérifiée

- Deux scans YARA réels : 16 événements dans minibank-yara, 6 fichiers par scan,
  aucune correspondance lors de ces séances. Scans déclenchés à la demande.
- Six bilans dans minibank-devsecops : pytest, Bandit, pip-audit, Ruff, mypy et YARA,
  tous avec code retour zéro. Pytest de cette séance : 31 réussites, 8 ignorés,
  sans activation de l'intégration. Le timeout d'intégration précédent reste documenté.
- Dix objets Kibana importés, avec panneaux YARA et DevSecOps.
- Export de métadonnées uniquement ; fichiers JSONL locaux conservés et rejouables.
- Ubuntu enp0s8 configurée en 192.168.100.20/24. Le réseau Docker monitoring_ui
  a été déplacé vers 10.77.100.0/24 pour supprimer le chevauchement.
- Kali déclaré en 192.168.100.10 : trois ICMP sans réponse ; lien non vérifié.
