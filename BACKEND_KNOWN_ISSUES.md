# Backend Known Issues

**Date:** 2026-12-02 (Asia/Calcutta)

| ID | Severity | Issue | Mitigation |
|---|---|---|---|
| K1 | High | Habari incomplete (0 Company) | Complete wizard; create Company before HR ops |
| K2 | High | `automystics_hrms` not installed on prod | Staging install after v16 retarget; backup; migrate; regression |
| K3 | High | Host MariaDB may listen publicly | Firewall / bind 127.0.0.1; ERPNext uses Docker DB |
| K4 | High | Custom app pins Frappe/ERPNext/HRMS **≥17** + Python **≥3.14**; prod is **16.x** | Widen `pyproject.toml` / validate on v16 bench before install |
| K5 | Med | InnoDB buffer pool 128MB | Raise with memory limit on `db` container |
| K6 | Med | Backups not verified off-server | Automate + restore drill |
| K7 | Med | Admin password historically drifted in `.env` | Sync secrets; rotate if exposed |
| K8 | Med | Install/migrate seeds workflows on Leave/Expense/Payroll Entry | Review for collisions with native HRMS UX before prod migrate |
| K9 | Med | `seed_demo_data` whitelisted; Custom DocPerm insert-only (no upgrade) | Gate demo API; document perm re-seed procedure |
| K10 | Low | india_payroll not installed | Install only if India compliance required |
| K11 | Low | Load tests not run | Staging + BACKEND_TEST_PLAN |
| K12 | Low | Data retention daily job can flag/delete if misconfigured | Configure policies carefully; dry-run first |
| K13 | Info | Site-per-tenant control plane absent | Follow MULTI_TENANT_ARCHITECTURE.md |
| K14 | Info | Password reset cannot email Administrator | Use named System Manager user |
| K15 | Info | `patches.txt` empty | Rely on DocType sync + install hooks; add patches for data migrations only |
