# Hostinger VPS Deployment

**Date:** 2026-12-02 (Asia/Calcutta)  
**Live:** https://erp360.automystics.tech on VPS `1609330` (KVM 4).

## As-deployed (Option 1 — budget / Stage 1)

| Item | Value |
|---|---|
| Host | `76.13.4.214` · Ubuntu 24.04 · CloudPanel |
| App path | `/opt/erp360` |
| Compose | `/opt/erp360/docker-compose.yml` project `erp360` |
| Edge | CloudPanel NGINX → `127.0.0.1:8090` |
| TLS | Let's Encrypt via `clpctl` |
| DNS | `erp360` A → VPS IPv4 |
| Metadata | `.hostinger/site.json` |

### Services
`backend`, `frontend`, `websocket`, `queue-short`, `queue-long`, `scheduler`, `db` (MariaDB 11.8), `redis-cache`, `redis-queue`.

### HRMS persistence
- `/opt/erp360/persistent/apps/hrms` bind-mounted.
- `/opt/erp360/persistent/ensure-hrms.sh` entrypoint links assets + pip editable install.

### Automystics CRM persistence (applied 2026-12-03 Asia/Calcutta)
- Bind `./persistent/apps/automystics_crm` → `/home/frappe/frappe-bench/apps/automystics_crm` on `backend`, `frontend`, `websocket`, `queue-*`, `scheduler`, `configurator`, `create-site` (live `/opt/erp360/docker-compose.yml`).
- Host path: `/opt/erp360/persistent/apps/automystics_crm` (rsync from repo `automystics_crm/`).
- `ensure-hrms.sh` runs `pip install -e apps/automystics_crm` and keeps `sites/apps.txt` in sync.
- After mount: recreate app containers, then `bench --site <site> migrate` on staging and production.
- Post-merge (PR #10): rsync repo `automystics_crm/` into `/opt/erp360/persistent/apps/automystics_crm`, `pip install -e`, migrate both sites. Staging smoke 2026-12-03: over-allocation blocked at 110%; Item `CRM-SMOKE-SVC` + Employee `HR-EMP-00001` seeded.

### Critical ops rule
Use **`docker compose -p erp360 -f /opt/erp360/docker-compose.yml`** only. Stock `frappe_docker/pwd.yml` breaks HRMS mounts and port mapping.

## Option 2 — recommended production (target)
1. App VPS: 8 vCPU / 32 GB / NGINX+Docker app stack.  
2. DB VPS: 4 vCPU / 16 GB / MariaDB only; private networking; **no public 3306**.  
3. External backup storage.  
4. Point `DB_HOST` in compose/common_site_config to private DB IP.

## Deploy / update checklist
1. Backup site + volumes.  
2. Pull image tags / custom app.  
3. `bench migrate` on site.  
4. `bench build` if assets changed; ensure HRMS symlink.  
5. Restart workers; smoke `/login` + one Desk DocType.  
6. Check Error Log + Email Queue.

## Rollback
Restore `sites` volume / DB dump from pre-change backup; pin previous image tag.
