# Backend Implementation Plan

**Date:** 2026-12-02 (Asia/Calcutta)  
**Constraint:** Preserve working erp360 functionality; no core forks; no destructive migrations without backup.

## Guiding decisions (approved direction)

1. **Modular monolith** on Frappe — not microservices/K8s.  
2. **SaaS tenancy:** Model B **site-per-customer** for independent customers; Model A **multi-Company** inside a customer site for groups.  
3. **Custom code** only in `automystics_hrms` (or future `automystics_saas` control-plane app).  
4. **Hostinger:** Option 1 (single VPS) now → Option 2 (split DB) when metrics justify.  
5. **MariaDB only** for ERPNext data.

## Phase map (matches brief §20)

| Phase | Name | Exit criteria | Destructive? |
|---|---|---|---|
| 1 | Architecture audit | This doc set merged | No |
| 2 | Tenancy design | MULTI_TENANT_ARCHITECTURE approved | No |
| 3 | DB & app config | Buffer pool, slow log, staging site | Low (config) |
| 4 | Security & permissions | MFA policy, MariaDB bind, seed gated | Low |
| 5 | API & jobs | Inventory + ops on prod | No core |
| 6 | Hostinger deploy prep | Runbooks match live compose | No |
| 7 | Backup & DR | Restore drill signed off | Read backups |
| 8 | Monitoring | Alerts for disk/RAM/queue/SSL | No |
| 9 | Perf & scale | Load test report | Staging only |
| 10 | Production readiness | Acceptance checklist green | Controlled |

## Near-term work packages (migration-safe)

### WP-0 — Freeze production footguns (1 change window)
- Document compose path; tag `/opt/erp360` backup tarball.
- UFW/CloudPanel: deny public 3306 or bind CloudPanel MariaDB to localhost if unused.
- Snapshot site: `bench --site erp360.automystics.tech backup --with-files`.

### WP-1 — Complete first-tenant business setup
- Finish Habari; create Company; enable essential HR masters.
- Create HR Admin user (non-Administrator) for day-to-day + password reset.

### WP-2 — Custom app on staging clone
- **First:** reconcile `pyproject.toml` (currently `frappe/erpnext/hrms >=17`) with erp360 **v16** — either widen pins for 16.x or plan a controlled stack upgrade (separate change window).
- `bench new-site staging.erp360...` **or** local Docker clone on matching versions.
- `bench get-app` / copy `automystics_hrms`; `bench --site … install-app automystics_hrms`.
- Run ~18 app tests; fix incompatibilities **in custom app only**.
- Review seeded Leave/Expense/Payroll Entry workflows vs native HRMS UX; gate `seed_demo_data`.
- Then install on production after backup.

### WP-3 — India payroll (if required)
- Install `india_payroll` compatible with HRMS 16.
- Configure statutory toggles; do not invent duplicate DocTypes.

### WP-4 — Database hardening
- Set Docker MariaDB `innodb_buffer_pool_size` via command/config (e.g. 4–8G with memory reservation).
- Enable slow query log; baseline indexes after real data.

### WP-5 — Tenant control plane (design → thin vertical slice)
- Registry table/site listing: customer, site_name, plan, status, created_at.
- Script: provision site → install apps → create Admin → set host → TLS → backup schedule.
- Suspend = disable users / maintenance page; delete = retain backups N days.

### WP-6 — Observability & DR
- Daily backup cron → encrypted offsite.
- Quarterly restore to staging.
- Minimal node exporter + MariaDB exporter + uptime check on `/login`.

### WP-7 — Performance evidence
- Synthetic ESS + Desk journeys at 25/50/100 VUs on staging.
- Payroll batch on synthetic 500 then 2000 employees.
- Publish `BACKEND_TEST_RESULTS.md`; **no capacity claim without numbers**.

## Explicit non-goals (this quarter)

- Kubernetes / service mesh.  
- Replacing MariaDB.  
- Forking frappe/erpnext/hrms.  
- Adding `customer_id` columns across core DocTypes.  
- Claiming 100+ concurrent users without load tests.

## Rollback strategy

| Change | Rollback |
|---|---|
| Custom app install | `bench uninstall-app` + restore backup |
| MariaDB tuning | Revert my.cnf / compose command; restart db |
| New site | Drop site after backup retention |
| NGINX / TLS | CloudPanel site config restore |

## Progress tracking

Update `BACKEND_PROGRESS.md` after each WP. Known issues → `BACKEND_KNOWN_ISSUES.md`.
