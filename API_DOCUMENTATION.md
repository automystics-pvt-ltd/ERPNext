# API Documentation

**Date:** 2026-12-02 (Asia/Calcutta)

## Conventions
- Frappe RPC: `/api/method/<dotted.path>`.
- REST: `/api/resource/<DocType>` (permission-checked by framework).
- Auth: session cookie or token; never rely on UI hiding.
- Custom APIs use `@frappe.whitelist()` and must call `frappe.only_for` / employee resolution / `has_permission` as appropriate.

## Custom APIs (`automystics_hrms`) — inventory

| Method | Purpose | Auth | Scope |
|---|---|---|---|
| `automystics_hrms.api.ess.get_context` | ESS bootstrap | Logged-in employee | Self |
| `…check_in_out` | Geofenced check-in/out | Employee | Self + consent |
| `…apply_leave` | Create Leave Application | Employee | Self |
| `…list_attendance` | Recent attendance | Employee | Self |
| `…list_login_history` | Access log | Employee | Self |
| `…record_login_location` | Optional GPS on login record | Employee | Self |
| `…submit_attendance_correction` | Correction request | Employee | Self |
| `…list_policies` / `acknowledge_policy` | Policies | Employee | Company |
| `…grant_location_consent` | Consent | Employee | Self |
| `…get_help_links` | Help links | Employee | — |
| `automystics_hrms.api.persona.get_dashboard` | Persona KPIs | Role-based | Role scope |
| `automystics_hrms.api.ops.get_ops_status` | Ops digest data | Privileged | System |
| `automystics_hrms.api.bootstrap.seed_demo_data` | Demo seed | **Restrict/disable in prod** | Site |

## Standard surfaces
Desk uses `/api/method` and `/api/resource` extensively; enforce via Role / User Permission / Company.

## Error handling
- Raise `frappe.PermissionError`, `ValidationError`, `AuthenticationError`.
- Do not return stack traces to clients (`developer_mode` off).

## Rate limiting
Framework limiters apply to password reset and can apply to custom methods via decorators — enable for public-ish endpoints.
