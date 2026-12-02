# HRMS Known Issues

## Critical / blocking

| ID | Issue | Impact | Mitigation |
|---|---|---|---|
| KI-001 | GitHub repo is a **sparse islands checkout** without in-tree `erpnext/` Python package | Cannot run native DocTypes from repo alone | Pilot bench links `/home/ubuntu/apps/erpnext-upstream` + get-app for `hrms` / `india_payroll`; custom app lives in-repo |
| KI-003 | Workspace HR card on `:8000` is still fixture-only | Looks like HR without DB | Point portal at `hrms.localhost:8001` REST later; do not fake payroll in Node |

## Open

| ID | Issue | Notes |
|---|---|---|
| KI-004 | Asset builds skipped on get-app (`--skip-assets`); CLI needs `assets` → `sites/assets` symlink for `assets.json` | Documented in seed/ops notes; `automystics_hrms.setup.assets.ensure_asset_links` re-links each app `public/` (and salvages orphaned `dist/`) on install/migrate |
| KI-006 | `Loan` / `Loan Application` DocTypes not in HRMS 17 | Use `Employee Advance` + `Salary Slip Loan`; install Frappe Lending if full loan lifecycle required |
| KI-007 | india_payroll package version reports `16.0.1` on develop while targeting Frappe 17 | Monitor upstream versioning; app installed and DocTypes synced |
| KI-009 | Pilot `systemctl` unavailable in this container | Existing MariaDB + systemctl shim + `mariadb_existing=true` |
| KI-010 | Desk list views can render blank (body flex-direction / `.result-container` height 0) after skipped/partial asset install | Mitigated via `automystics_desk.css` (`app_include_css`) + full `public/` asset relink so ERPNext/HR/Automystics logos and support files serve under `/assets/...` |

## Resolved

| ID | Issue | Resolution |
|---|---|---|
| KI-R04 | Payroll e2e not certified | Slip + accrual JE + bank JE verified on site |
| KI-R05 | No mobile ESS | `/ess` + `/hr-home` + PWA assets shipped |
| KI-R01 | Redis/MariaDB not running | Started services; Pilot Redis on 13001/11001 via `pilot start` |
| KI-R02 | HRMS install failed (Redis 13001 refused) | Start Pilot before `install-app` |
| KI-R03 | Company create failed (Warehouse Type Transit / Gender / assets.json) | Seed ensures warehouse types, genders; assets symlink for CLI |
| KI-002 | Stuck Pilot bench `.initializing` | Dropped; created `automystics-hrms` |
