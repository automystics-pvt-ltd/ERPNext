# Database Design

**Date:** 2026-12-02 (Asia/Calcutta)

## Engine and encoding
- MariaDB Community **11.8.x** (production verified 11.8.10).
- InnoDB only for ERPNext tables.
- `utf8mb4` / `utf8mb4_unicode_ci` (compose already sets utf8mb4).

## Tenancy mapping
| Concept | Storage |
|---|---|
| SaaS customer | Dedicated Frappe site → dedicated MariaDB database |
| Related companies | `tabCompany` rows inside that database |
| Files | Site filesystem (not BLOBs in MariaDB) |

## Schema ownership
- Core / ERPNext / HRMS schema: framework migrations only.
- Custom: `automystics_hrms` DocType JSON + patches.txt.
- No manual ALTER on core tables.

## Connection pattern
- App containers → `db:3306` on Docker network.
- Credentials in `site_config.json` / secrets — never in git.
- Host CloudPanel MariaDB is **separate**; do not point ERPNext at it unless intentional.

## Growth domains
Employees, Employee Checkin, Attendance, Leave Application, Salary Slip, Email Queue, Error Log, Files, custom login history — size via `information_schema` monthly.

## Transactions
Use Frappe `frappe.db.sql` / ORM / `frappe.db.commit` patterns; wrap payroll submit and bulk imports in framework document submit (native transactions).
