# HRMS Permission Audit

Date: 2026-12-02 IST

## Role Profiles

Automystics Super Admin, HR Admin, HR Manager, HR Executive, Payroll Admin, Finance Manager, Department Manager, Reporting Manager, Employee — created via `install.ensure_role_profiles`.

## Sample matrix (live)

| User | Roles (effective) | Salary Slip R/C | Payroll Entry R/C | Employee Checkin R/C | Leave Application R/C |
|---|---|---|---|---|---|
| Administrator | System Manager + Automystics roles | T/T | T/T | T/T | T/T |
| asha.verma@automystics.com | Employee | T/F | F/F | T/T | T/T |

## Enforcement notes

- Permissions enforced via DocPerm / Custom DocPerm + `frappe.has_permission` in ESS APIs (`_require_employee`, insert without ignore_permissions on Checkin).
- Login History readable by Employee (own rows filtered in `list_login_history`); HR Admin can filter by employee.
- Salary / bank field permlevels: **not fully customized** — rely on native HRMS permlevels + Payroll Admin role; tracked as G-009 partial.
- Department Manager / Reporting Manager team scoping in persona dashboard uses `reports_to` / department filters; **User Permission** documents for hard DB scoping still open.

## API security checks

| API | Guest | Employee | Admin |
|---|---|---|---|
| `ess.get_context` | AuthError | Own employee | OK / no employee |
| `ess.check_in_out` | AuthError | Own only | Needs employee link |
| `persona.get_dashboard` | AuthError | Employee KPIs | Super Admin KPIs |
