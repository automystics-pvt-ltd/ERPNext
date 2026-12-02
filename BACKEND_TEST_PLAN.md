# Backend Test Plan

**Date:** 2026-12-02 (Asia/Calcutta)

## Functional
| Area | Cases |
|---|---|
| DB | Connect, migrate dry-run, utf8mb4 |
| Auth | Login, logout, reset (non-Administrator), session expiry |
| RBAC | Role cannot read restricted DocType |
| Company | User Permission blocks cross-company |
| Tenant (future) | Site A data invisible on Site B |
| HR | Employee, Attendance, Leave, Checkin |
| Payroll | Slip generate async; no sync timeout in API |
| Files | Private file 403 for wrong user |
| Jobs | Scheduler tick; failed job visible |
| Backup | backup + restore drill |

## Performance (do not claim pass until measured)
- 25 / 50 / 100 concurrent Desk or API users.
- Payroll batch 2,000 employees.
- Attendance import bulk.
- Large report export.

## Environments
Run automated tests in CI against throwaway site; load tests only on staging, never production without window.
