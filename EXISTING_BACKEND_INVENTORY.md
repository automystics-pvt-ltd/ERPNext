# Existing Backend Inventory

**Date:** 2026-12-02 (Asia/Calcutta)  
**Sources:** Production site `erp360.automystics.tech` + git `automystics_hrms/` (detailed inventory via [Inventory automystics_hrms app](bc-fa739fe3-fbf0-56d2-b648-2ce94f3152a3)) + prior `HRMS_*.md` Pilot notes.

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

## C. Custom app metadata (`automystics_hrms` — git)

| Field | Value |
|---|---|
| Path | `automystics_hrms/` (module under `automystics_hrms/automystics_hrms/`) |
| `required_apps` (hooks) | `erpnext`, `hrms` |
| Bench deps (`pyproject.toml`) | **frappe/erpnext/hrms `>=17.0.0-dev,<18`** |
| `requires-python` | **≥3.14** |
| `india_payroll` | Mentioned in comments/README; **not** in `required_apps` |
| Install hooks | `after_install` / `after_migrate` → `automystics_hrms.install` |
| Desk | `/desk/automystics-hr` via `add_to_apps_screen` |
| Patches | `patches.txt` **empty** (schema via DocType JSON + install Custom Fields) |

**Version skew:** Production erp360 is **Frappe/ERPNext/HRMS 16.x**. Custom app pins **17 develop**. Must retarget or validate on v16 before `install-app`.

## D. Custom DocTypes (10 JSON; 9 + 1 child)

| DocType | Purpose |
|---|---|
| Attendance Correction Request | Submittable; on submit creates native Employee Checkin |
| Authorised Work Location | Company geofence (lat/lon/radius) |
| Employee Location Consent | Submittable consent before geofenced check-in |
| Employee Login History | Session audit via auth hooks (≠ attendance) |
| Exit Clearance Checklist | Submittable FnF departmental clearance |
| Exit Clearance Item | Child table for checklist lines |
| Company Policy | HR policy documents |
| Policy Acknowledgement | Employee acknowledgements |
| Approval Delegation | Temporary approval authority |
| Data Retention Policy | Retention days / expiry action per DocType |
| HR Integration Registry | Integration health/metadata for ops |

**Script Report:** Attendance Exceptions (Employee Checkin).

## E. Whitelisted APIs

All `@frappe.whitelist()` (no `allow_guest`). FQ = `automystics_hrms.api.<module>.<fn>`.

| Module | Methods |
|---|---|
| `api.ess` | `get_context`, `check_in_out`, `apply_leave`, `list_attendance`, `list_login_history`, `record_login_location`, `submit_attendance_correction`, `list_policies`, `acknowledge_policy`, `grant_location_consent`, `get_help_links` |
| `api.persona` | `get_dashboard` (+ persona resolvers) |
| `api.ops` | `get_ops_status` (HR/Payroll/Super Admin / System Manager) |
| `api.bootstrap` | `seed_demo_data` (**gate/disable in prod**) |

Hooks: `require_type_annotated_api_methods = True`, `use_json_request_body = True`.

## F. Hooks and jobs

**Present**
- `doc_events`: Employee Checkin `validate` (geofence + consent); Payroll Entry `validate` (overlap) + `on_submit` (accrual guard)
- Daily scheduler: leave-allocation reminders, missing checkout, document expiry, ops digest, retention flags
- `on_session_creation` / `on_logout` → login history
- Website routes: `/ess`, `/hr-home`, `/hr-help`
- Workspace Automystics HR; desk CSS/JS (Shift+E → `/ess`)

**Absent in hooks:** `fixtures`, `boot_session`, `override_whitelisted_methods`, `override_doctype_class`, `permission_query_conditions`, `has_permission`

## G. Roles, permissions, workflows (seeded on install/migrate)

**Custom roles:** Super Admin, HR Admin, HR Executive, Payroll Admin, Finance Manager, Department Manager, Reporting Manager (+ 9 Automystics role profiles).

**Permissions:** `ensure_role_permissions()` inserts Custom DocPerm when none exist (does **not** upgrade existing matrices).

**Workflows seeded:** Leave Application Approval; Attendance Correction Approval; Expense Claim Approval; Payroll Entry Approval (adds `workflow_state` Custom Field where missing). **Risk:** collisions with native HRMS submit UX on Leave/Expense/Payroll.

**Enterprise seed:** User Permissions, Branch, default policies, retention, integration registry, email templates; optional India Payroll Settings fields if present.

## H. Overrides (extend, not fork)

- Geofence / consent on Employee Checkin validate  
- Payroll Entry overlap + accrual guards  

## I. Tests (custom app)

| File | ~Methods | Focus |
|---|---|---|
| `test_enterprise_validation.py` | 6 | Enterprise seeds |
| `test_gap_validation.py` | 9 | Gap closures |
| `test_geofence_and_payroll.py` | 3 | Geofence + payroll |
| **Total** | **~18** | Frappe `IntegrationTestCase` |

Not executed against erp360 production in this audit.

## J. Standard ERPNext/HRMS surface (production)

- ~1028 DocTypes, 103 Scheduled Job Types.  
- Modules: HR, Leaves, Shift and Attendance, Payroll, Expenses, Recruitment, Performance, Tenure, Tax and Benefits.  
- No production Workflows yet (arrive with custom migrate).

## K. Integrations

| Integration | Prod status |
|---|---|
| Email Queue / SMTP | Configured (Postfix) |
| Biometric device | Not configured |
| Bank payment export | Not configured |
| S3 / external files | Not configured (local site files) |
| India statutory (`india_payroll`) | Not installed; custom app soft-touches Payroll Settings only |

## L. Frontend islands (repo)

`islands/` Vue islands for Project Overview / Costing — separate from HRMS ESS; not in Docker erp360 runtime unless packaged into an installed app.

## M. Hostinger metadata

`.hostinger/site.json` — VPS id, CloudPanel reverse proxy, DNS, TLS, Habari/email fixes.
