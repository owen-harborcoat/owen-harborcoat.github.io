# Docker Network Segmentation — Flat vs. Segmented vs. Zero-Lateral

A network-security design exercise: take a multi-service storefront application
(nginx → storefront app → Postgres + Redis) and progressively harden its network
architecture in Docker, verifying each design by probing it.

Three architectures, escalating in isolation:

1. **Flat** (`diagram-p1-flat.png`) — the baseline: every service on one default
   bridge network. Any container can reach any other, including the database.
2. **Two-network segmentation** (`docker-compose-p2.yml`, `diagram-p2-segmented.png`)
   — splits the stack into a frontend network (nginx ↔ app) and a backend network
   (app ↔ Postgres/Redis). The database is no longer reachable from the edge;
   only the app tier straddles both networks.
3. **Zero-lateral** (`docker-compose-p3.yml`, `diagram-p3-zerolateral.png`) — the
   hardened design: database port kept internal-only (no host publish), service
   isolation enforced so a compromise of any single tier can't pivot sideways.

Each design was verified by actually probing it — exec'ing into containers and
confirming which services could and couldn't reach the database — and documented
with a full security analysis and remediation runbook.

**Stack:** Docker Compose, multi-network bridge topologies, service isolation,
port-publish discipline.

*Course project (UCSC TIM 175, Information Systems & Enterprise IT). The scenario
company is fictional; the architectures are real, working Compose files.*
