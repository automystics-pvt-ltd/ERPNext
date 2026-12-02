# Backend Test Results

**Date:** 2026-12-02 (Asia/Calcutta)

## Gap-closure verification (production erp360)

| Test | Result | Notes |
|---|---|---|
| HTTPS `/login` | Pass | 200 |
| HRMS assets | Pass | logo 200 |
| Habari / Company | Pass | Automystics Pvt Ltd / INR / Asia/Kolkata |
| Employee CRUD smoke | Pass | `HR-EMP-00001` created |
| Apps installed | Pass | frappe, erpnext, hrms, india_payroll, automystics_hrms |
| Workflows seeded | Pass | Leave, Attendance Correction, Expense Claim (Payroll opt-in) |
| Demo seed blocked | Pass | PermissionError on prod hostname |
| InnoDB buffer pool | Pass | 4G |
| Slow query log | Pass | ON |
| Host DB bind | Pass | 127.0.0.1:3306 only |
| Backup + gunzip -t | Pass | `/opt/erp360/backups/offsite` + cron 02:15 UTC |
| Staging site | Pass | `staging.erp360.local` (frappe+erpnext) |
| Concurrent `/login` 25 | Pass | light smoke (see artifact log) |
| Concurrent `/login` 50 | Pass | light smoke — **not** a Desk capacity claim |
| Concurrent 100 Desk/API | Not run | Still blocked for capacity claims |
| Payroll 2000 emp | Not run | |

## Notes
Do not market “100+ concurrent users supported” until G-PERF-01 full campaign completes with p95/error budgets.
