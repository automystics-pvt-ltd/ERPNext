# Backend Progress

**Date:** 2026-12-02 (Asia/Calcutta)

## Phase 1 — Audit
Completed earlier (doc set + inventory).

## Gap closure (this turn)

### Inspected
- Live erp360 compose, host Percona bind, Docker MariaDB vars, Habari state, app mounts.

### Implemented (production + repo)
- Completed Habari → Company **Automystics Pvt Ltd** (INR, Asia/Kolkata).
- Bound host Percona to `127.0.0.1`; UFW deny 3306/33060.
- Tuned Docker MariaDB: buffer pool **4G**, slow query ON, max_connections 200.
- Installed **india_payroll 16.2.0** and **automystics_hrms 0.0.1** (persistent mounts + ensure script).
- Retargeted custom app deps to **Frappe/ERPNext/HRMS >=16,<18**; gated demo seed; DocPerm force-sync option; Payroll workflow opt-in; checkin fields patch; private file ACL test.
- Daily backup cron with gunzip integrity to `/opt/erp360/backups/offsite`.
- Staging site `staging.erp360.local` (frappe+erpnext).
- Tenant provisioning script + deploy runbooks under `deploy/`.

### Modified files (repo)
- `automystics_hrms/**` (pyproject, bootstrap, install, workflows, patches, tests)
- `deploy/**`, architecture docs, `.hostinger/site.json`

### Migration implications
- Production site now has additional apps/DocTypes/workflows. Restore from pre-change backup if rollback needed.
- Host MySQL restart briefly interrupted CloudPanel DB only (not Docker ERPNext DB).

### Tests
See `BACKEND_TEST_RESULTS.md` (Habari, apps, demo gate, DB tune, backup, staging, 25/50 `/login` smoke).

### Remaining risks
- External object-storage offsite still recommended.
- Full Desk/API 100 VU load + payroll 2000 emp not run.
- Prometheus/Grafana and separate DB VPS deferred (Stage 2).
- Staging has no public DNS/TLS yet.
