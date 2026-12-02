# Backend Known Issues

**Date:** 2026-12-02 (Asia/Calcutta)

| ID | Severity | Issue | Mitigation |
|---|---|---|---|
| K1 | High | Habari incomplete (0 Company) | Complete wizard; create Company before HR ops |
| K2 | High | `automystics_hrms` not installed on prod | Install from git after backup; migrate; regression |
| K3 | High | Host MariaDB may listen publicly | Firewall / bind 127.0.0.1; ERPNext uses Docker DB |
| K4 | Med | InnoDB buffer pool 128MB | Raise with memory limit on `db` container |
| K5 | Med | Backups not verified off-server | Automate + restore drill |
| K6 | Med | Admin password historically drifted in `.env` | Sync secrets; rotate if exposed |
| K7 | Low | india_payroll not installed | Install only if India compliance required |
| K8 | Low | Load tests not run | Staging + BACKEND_TEST_PLAN |
| K9 | Info | Site-per-tenant control plane absent | Follow MULTI_TENANT_ARCHITECTURE.md |
| K10 | Info | Password reset cannot email Administrator | Use named System Manager user |
