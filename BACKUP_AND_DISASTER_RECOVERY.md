# Backup and Disaster Recovery

**Date:** 2026-12-02 (Asia/Calcutta)

## Targets (initial)
| Metric | Target |
|---|---|
| RPO | ≤ 24 h (daily backup); improve with binlogs later |
| RTO | ≤ 4 h for single-site restore on same VPS |
| Retention | 14 daily local; 30 days off-server |

## What to back up
1. MariaDB dump / `bench backup` (DB + private files).
2. Docker volumes under `/var/lib/docker/volumes` for `erp360_*` (or named volumes).
3. `/opt/erp360/docker-compose.yml`, `.env`, `persistent/`.
4. CloudPanel site vhost + SSL metadata.
5. DNS records snapshot (A for erp360).

## Daily procedure (Stage 1)
```bash
docker compose -p erp360 -f /opt/erp360/docker-compose.yml exec backend \
  bench --site erp360.automystics.tech backup --with-files
# Copy sites/.../private/backups/*.sql.gz + files to off-server storage
# Verify archive size > 0 and gunzip -t on SQL
```

## Restore (site)
1. Stop workers briefly if needed.
2. `bench --site … restore /path/to/backup.sql.gz --with-public-files … --with-private-files …`
3. `bench migrate`; restart frontend/backend/workers.
4. Smoke login + sample DocTypes.

## Tenant (future site-per-customer)
Backup/restore **per site database and site folder**; never restore Tenant A dump onto Tenant B.

## Verification rule
A backup is not “done” until integrity check + periodic restore drill (quarterly minimum).

## Gaps today
Off-server encrypted copy and automated restore drill are **not** fully automated yet — Phase 7.
