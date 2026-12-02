# HRMS Architecture

## Environment audit (2026-12-02, Asia/Calcutta)

| Component | Status | Version / notes |
|---|---|---|
| This repository (`automystics-pvt-ltd/ERPNext`) | Sparse checkout | Project islands + metadata only; **no** `erpnext/` Python package in-tree |
| Frappe Framework | Pilot bench `automystics-hrms` | `17.x.x-develop` |
| ERPNext | Linked upstream + installed on site | `17.x.x-develop` |
| Frappe HR (`hrms`) | Installed on `hrms.localhost` | `17.0.0-dev` |
| India Payroll | Installed on `hrms.localhost` | `16.0.1` (develop branch) |
| Custom app | `/agent/repos/ERPNext/automystics_hrms` | Linked into bench apps |
| Runtime | Pilot web `:8001` | Native Desk + `/ess` + `/hr-home` |
| Database | MariaDB `11.8.10` + Pilot Redis 13001/11001 | `mariadb_existing=true` |

## Design principles

1. **Native first** — Employee, Attendance, Leave, Payroll, Expense Claim, Recruitment, Appraisal, Training, Asset Assignment, and Exit flows come from **Frappe HR (`hrms`)** and **ERPNext**, never reimplemented.
2. **India statutory layer** — PF/EPF, ESI, PT, LWF, tax regimes come from **`india_payroll`**.
3. **Custom app only for gaps** — `automystics_hrms` holds Automystics roles/profiles, login/location audit, geofence/consent, corrections, exit checklist, mobile ESS, persona dashboards, schedulers. **No edits** to core apps.
4. **Server-side security** — Role + Role Profile + Custom DocPerm + `frappe.has_permission`; salary/bank restricted to Payroll/Finance/HR Admin.
5. **Attendance ≠ Login** — `Employee Checkin` never created from session hooks; `Employee Login History` never marks presence.
6. **Mobile + desktop** — Responsive ESS at `/ess` (PWA-capable) and persona home at `/hr-home`; Desk remains source of truth for HR Admin/Payroll.

## Target bench topology

```
pilot bench: automystics-hrms
├── frappe
├── erpnext
├── hrms
├── india_payroll
└── automystics_hrms
    ├── DocTypes (login history, consent, geofence, corrections, exit checklist)
    ├── www/ess + www/hr_home (mobile-first)
    ├── api/ess.py + api/persona.py
    └── public/ess (css/js/manifest/sw)
```

## Module → ownership map

| Capability | Owner | Custom app |
|---|---|---|
| Employee lifecycle, org, leave, shifts, payroll engine | `hrms` / `erpnext` | Role profiles, perm packs |
| India statutory | `india_payroll` | Fixtures / validation only |
| GPS geofenced check-in + consent | **custom** + native Checkin | hooks + ESS API |
| Attendance corrections | **custom** DocType | creates native Checkin on submit |
| Login/logout / device / optional GPS | **custom** | `on_session_creation` / `on_logout` |
| Mobile ESS (check-in, leave, payslip, access log) | **custom** `/ess` | wraps native DocTypes via API |
| Persona dashboards | **custom** `/hr-home` | server KPIs by role |
| Missing checkout / doc expiry / leave expiry mails | **custom** schedulers | daily jobs |

## Persona model (same ERPNext site)

Role Profiles: `Automystics Super Admin`, `HR Admin`, `HR Manager`, `HR Executive`, `Payroll Admin`, `Finance Manager`, `Department Manager`, `Reporting Manager`, `Employee`.

`automystics_hrms.api.persona.get_dashboard` resolves the highest-priority persona and returns KPIs/nav/pending actions. Unauthorized DocTypes are never queried for managers without team scope.

## Payroll pipeline (native)

```
Employee → Salary Structure/Assignment → Attendance/Leave/LOP
  → Payroll Entry → Salary Slip (+ india_payroll)
  → Accrual JE → Bank JE / Payment
```

## Non-goals

- Forking `hrms` / `india_payroll` / `erpnext` / `frappe`.
- Separate apps per persona.
- Auto check-in on login or auto check-out on logout.
- Continuous GPS tracking without consent.
