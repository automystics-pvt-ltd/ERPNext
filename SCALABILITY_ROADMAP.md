# Scalability Roadmap

**Date:** 2026-12-02 (Asia/Calcutta)

## Stage 1 (current) — single VPS Docker
All services colocated. Validate ≤ 25–50 concurrent users with monitoring before claiming more.

## Stage 2 — split database
Dedicated MariaDB VPS; private network; tune buffer pool; off-server backups.

## Stage 3 — workers & Redis focus
Separate worker host or more queue containers; job priorities for payroll; reporting off-peak.

## Stage 4 — multi-app nodes
Load-balanced frontends/backends; shared/S3 file storage; read replicas only if Frappe-compatible patterns validated.

## Stage 5 — SaaS control plane
Automated site provisioning, capacity-based placement, DR runbooks per region/VPS pool.

## Explicit non-goals (until measured need)
Kubernetes, microservices split of Frappe, premature sharding.
