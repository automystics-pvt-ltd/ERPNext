# HRMS Known Issues

## Critical / blocking

| ID | Issue | Impact | Mitigation |
|---|---|---|---|
| KI-001 | GitHub repo is a **sparse islands checkout** without in-tree `erpnext/` Python package | Cannot run native DocTypes from repo alone | Pilot bench links upstream + get-app; custom app in-repo |
| KI-003 | Workspace HR card on `:8000` is still fixture-only | Looks like HR without DB | Use `hrms.localhost:8001` |

## Open

| ID | Issue | Notes |
|---|---|---|
| KI-004 | Asset builds skipped on get-app (`--skip-assets`) | `ensure_asset_links` re-links public/ on migrate |
| KI-006 | `Loan` DocTypes not in HRMS 17 | Use Employee Advance; optional Frappe Lending |
| KI-007 | india_payroll version `16.0.1` on Frappe 17 develop | Monitor upstream |
| KI-009 | Pilot `systemctl` unavailable in container | MariaDB + shim |
| KI-010 | Desk blank lists after partial assets | Mitigated via `automystics_desk.css` |
| KI-011 | India statutory registration numbers blank | Payroll Settings toggles on; ops must enter EPF/ESIC/PT/LWF numbers |
| KI-012 | Email Account (SMTP) not configured | Digests/payslip mail queued only when SMTP set |
| KI-013 | Biometric + bank integrations Not Configured | Documented in HR Integration Registry; need vendor credentials |
| KI-014 | Single company demo | Multi-company isolation native but 2nd entity not seeded |
| KI-015 | ESS camera/profile upload | Desk Employee form interim |
| KI-016 | Physical iOS/Android farm absent | Responsive 390/1280 evidence only |
| KI-017 | Leave Policy Assignment count=0 | Assign Leave Policy to employees for accrual automation |
| KI-018 | Field-level bank/salary permlevels incomplete | Role DocPerm matrix present; permlevel fine-tuning TBD |

## Resolved

| ID | Issue | Resolution |
|---|---|---|
| KI-R04 | Payroll e2e not certified | Slip + accrual JE + bank JE verified |
| KI-R05 | No mobile ESS | `/ess` + `/hr-home` shipped |
| KI-R01 | Redis/MariaDB not running | Services started |
| KI-R02 | HRMS install Redis refused | Start Pilot Redis first |
| KI-R03 | Company create Warehouse/Gender/assets | Seed + assets symlink |
| KI-002 | Stuck Pilot `.initializing` | Recreated bench |
| KI-R06 | No approval workflows | Leave/Correction/Expense/Payroll Entry WFs |
| KI-R07 | No enterprise policy/delegation/retention/ops | Custom DocTypes + APIs + report |
| KI-R08 | Error Log table missing | Restored via migrate |
| KI-R09 | Salary assignment seed before joining date | `from_date` uses `date_of_joining` |
