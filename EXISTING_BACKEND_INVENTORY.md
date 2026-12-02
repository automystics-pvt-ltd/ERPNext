# Existing Backend Inventory

**Date:** 2026-12-02 (Asia/Calcutta)  
**Sources:** Production site `erp360.automystics.tech` + git `automystics_hrms/` + prior `HRMS_*.md` Pilot notes.

## A. Production installed apps

| App | Version | Role |
|---|---|---|
| frappe | 16.62.0 | Framework, Desk, auth, files, email, jobs |
| erpnext | 16.61.0 | Accounting, inventory, CRM, projects, assets |
| hrms | 16.60.1 | HR, leave, attendance, payroll, recruitment, performance |

**Not on production:** `automystics_hrms`, `india_payroll`, payments extras.

## B. Sites and configuration

| Key | Value |
|---|---|
| Site | `erp360.automystics.tech` |
| `host_name` | set in site_config |
| DB | MariaDB `_300acb36a642febb` |
| Redis cache | `redis://redis-cache:6379` |
| Redis queue | `redis://redis-queue:6379` |
| `dns_multitenant` | `true` (bench can host more sites later) |
| Developer mode | off |

## C. Custom DocTypes (`automystics_hrms` — git)

| DocType | Purpose |
|---|---|
| Attendance Correction Request | Employee correction → native Checkin on approve |
| Authorised Work Location | Geofence points for ESS check-in |
| Employee Location Consent | GPS consent records |
| Employee Login History | Session/device audit (≠ attendance) |
| Exit Clearance Checklist (+ Item) | FnF clearance checklist |
| Company Policy | Policy documents |
| Policy Acknowledgement | Employee acknowledgements |
| Approval Delegation | Temporary approval delegate |
| Data Retention Policy | Retention rules + daily flag job |
| HR Integration Registry | Integration health registry |

## D. Whitelisted APIs (`automystics_hrms`)

| Module | Methods |
|---|---|
| `api.ess` | `get_context`, `check_in_out`, `apply_leave`, `list_attendance`, `list_login_history`, `record_login_location`, `submit_attendance_correction`, `list_policies`, `acknowledge_policy`, `grant_location_consent`, `get_help_links` |
| `api.persona` | `get_dashboard` |
| `api.ops` | `get_ops_status` |
| `api.bootstrap` | `seed_demo_data` (**dangerous in prod**) |

## E. Hooks and jobs (custom)

- `doc_events`: Employee Checkin validate; Payroll Entry validate/on_submit  
- `on_session_creation` / `on_logout`: login history  
- Daily scheduler: leave reminders, missing checkout, document expiry, ops digest, retention flags  
- WWW: `/ess`, `/hr-home`, `/hr-help`  
- Workspace: Automystics HR  

## F. Overrides (extend, not fork)

- `overrides/employee_checkin.py` — geofence validation  
- `overrides/payroll_entry.py` — duplicate-period / submit guards  

## G. Tests (custom app)

| File | Approx LOC | Focus |
|---|---|---|
| `test_geofence_and_payroll.py` | 78 | Geofence + payroll path |
| `test_gap_validation.py` | 97 | Gap closures |
| `test_enterprise_validation.py` | 98 | Enterprise seeds |

**Pilot-reported:** 18 app tests previously green on Pilot; **not executed on erp360 production** in this audit.

## H. Standard ERPNext/HRMS surface (production)

- ~1028 DocTypes, 103 Scheduled Job Types, HR modules: HR, Leaves, Shift and Attendance, Payroll, Expenses, Recruitment, Performance, Tenure, Tax and Benefits.  
- Roles include ESS, Leave/Expense Approver, Employee, etc.  
- No production Workflows yet (custom app seeds workflows on migrate).

## I. Integrations

| Integration | Prod status |
|---|---|
| Email Queue / SMTP | Configured (Postfix) |
| Biometric device | Not configured |
| Bank payment export | Not configured |
| S3 / external files | Not configured (local site files) |
| India statutory (`india_payroll`) | Not installed |

## J. Frontend islands (repo)

`islands/` Vue islands for Project Overview / Costing — separate from HRMS ESS; not part of Docker erp360 runtime unless packaged into an installed app.

## K. Hostinger metadata

`.hostinger/site.json` — VPS id, CloudPanel reverse proxy, DNS, TLS, recent Habari/email fixes.
