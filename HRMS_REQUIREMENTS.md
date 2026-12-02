# HRMS Requirements Checklist

Status: `N` native · `C` custom · `I` config · `-` not started · `~` in progress · `✓` verified

## Platform & devices

| ID | Requirement | Owner | Status |
|---|---|---|---|
| P1 | Frappe 17 + ERPNext 17 + hrms + india_payroll | platform | ✓ |
| P2 | Custom app `automystics_hrms` (no core forks) | C | ✓ |
| P3 | Mobile-first ESS `/ess` + PWA manifest/SW | C | ✓ |
| P4 | Persona home `/hr-home` | C | ✓ |
| P5 | Responsive 390px–1280px layouts | C | ✓ |

## Personas & security

| ID | Requirement | Owner | Status |
|---|---|---|---|
| Sec1 | 9 custom roles + Role Profiles | C | ✓ |
| Sec2 | Backend Custom DocPerm matrix | C | ✓ |
| Sec3 | Persona dashboard KPIs server-scoped | C | ✓ |
| Sec4 | Login/logout history (device/browser/duration) | C | ✓ |
| Sec5 | Optional login GPS with explicit permission | C | ✓ |
| Sec6 | Attendance never implied by login/logout | C | ✓ |

## Attendance & ESS

| ID | Requirement | Owner | Status |
|---|---|---|---|
| A1 | Check-in/out via ESS with server time | N+C | ✓ |
| A2 | GPS + geofence + consent | C | ✓ |
| A3 | Device/browser/source on Checkin (Custom Fields) | C | ✓ |
| A4 | Duplicate IN/OUT prevention | N+C | ✓ |
| A5 | Attendance correction requests | C | ✓ |
| A6 | Missing checkout reminders | C | ✓ |
| S1 | Leave apply + balances in ESS | N+C | ✓ |
| S2 | Payslip list in ESS | N+C | ✓ |
| S3 | Own login history in ESS | C | ✓ |

## Payroll & lifecycle (native reuse)

| ID | Requirement | Owner | Status |
|---|---|---|---|
| Pay1 | Structure → slip → accrual JE → bank JE | N | ✓ |
| Pay2 | India payroll app installed | india_payroll | ✓ |
| E1–E6 | Employee lifecycle DocTypes present | N | ✓ |
| X1–X6 | Expense/advance/recruitment/training/exit smoke | N+C | ✓ |

## Still open / config-heavy

| ID | Requirement | Status |
|---|---|---|
| Pay7–9 | Full statutory UI enablement per company | ~ |
| Sec2b | User Permission company/dept scoping fixtures | ~ |
| UX workflow | Multi-level leave/expense/payroll Workflow docs | ~ |
| UX reports | Dedicated Script Reports for login map export | - |

Acceptance: `✓` only after live API/Desk/ESS verification.
