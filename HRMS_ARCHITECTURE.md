# HRMS Architecture

## Environment audit (2026-12-02, Asia/Calcutta)

| Component | Status | Version / notes |
|---|---|---|
| This repository (`automystics-pvt-ltd/ERPNext`) | Sparse checkout | Project islands + metadata only; **no** `erpnext/` Python package in-tree |
| Frappe Framework | Pilot bench `automystics-hrms` | `17.x.x-develop` (`d8a4b74`) |
| ERPNext | Linked upstream + installed on site | `17.x.x-develop` (`06b8c33`) |
| Frappe HR (`hrms`) | Installed on `hrms.localhost` | `17.0.0-dev` |
| India Payroll | Installed on `hrms.localhost` | `16.0.1` (develop branch) |
| Custom app | `/agent/repos/ERPNext/automystics_hrms` | Linked into bench apps |
| Runtime | Pilot web `:8001` + workspace `:8000` | Native Desk on 8001; workspace fixtures still on 8000 |
| Database | MariaDB `11.8.10` + Pilot Redis 13001/11001 | `mariadb_existing=true` |

## Design principles

1. **Native first** — Employee, Attendance, Leave, Payroll, Expense Claim, Loan, Recruitment, Appraisal, Training, Asset Assignment, and Exit flows come from **Frappe HR (`hrms`)** and **ERPNext**, never reimplemented.
2. **India statutory layer** — PF/EPF, ESI, PT, LWF, tax regimes, Form 16/24Q hooks come from **`india_payroll`**, not custom formulas that duplicate it.
3. **Custom app only for gaps** — `automystics_hrms` holds Automystics-specific roles, workflows, dashboards, login/location audit, fixtures, and permission packs. **No edits** to `frappe`, `erpnext`, `hrms`, or `india_payroll` core.
4. **Server-side security** — Role + User Permission + `frappe.has_permission` / `frappe.read_doc`; salary/bank fields restricted to Payroll/Finance roles.
5. **Multi-company** — All HR documents keyed by `company`; User Permissions scope HR Executive / Department Manager / Employee.

## Target bench topology

```
pilot bench: automystics-hrms
├── frappe          (develop / 17.0.0-dev)
├── erpnext         (develop / linked upstream clone)
├── hrms            (develop)
├── india_payroll   (develop)
└── automystics_hrms  (custom — this repository)
```

Site: `hrms.localhost` (dev), MariaDB or Pilot SQLite lite-mode for local CI; production uses MariaDB.

## Module → ownership map

| Capability | Owner app | Custom app role |
|---|---|---|
| Employee, onboarding, history, promotion, transfer, separation | `hrms` | Role pack, directory portal, onboarding checklist extras |
| ESS (profile, leave, attendance, payslip, expenses) | `hrms` frontend + Desk | Branding, consent UX for location |
| Org (Company, Branch, Dept, Designation, hierarchy) | `erpnext` / `hrms` | Directory report + workspace |
| Attendance, shifts, auto attendance, OT, corrections | `hrms` | Missing-punch workflow + notifications |
| Leave types, allocation, accrual, encashment | `hrms` | Policy fixtures for Automystics |
| Payroll engine, salary structures, slips, accounting | `hrms` + `erpnext` | Duplicate-posting guards, Automystics salary component set |
| India PF/ESI/PT/LWF/TDS/gratuity | `india_payroll` (+ `hrms` gratuity) | Effective-date fixtures; validation tests |
| Expenses, loans, recruitment, performance, training | `hrms` | Workflows + dashboards |
| Employee assets | `erpnext` Asset + `hrms` assignment | Return checklist on exit |
| Exit / FnF | `hrms` | Full & final checklist DocType if gap |
| Login/logout + authorised location (consent) | **custom** | New DocTypes + hooks |
| Role matrix (Super Admin … Employee) | **custom** fixtures | `role_permissions` + custom roles |
| Dashboards / scheduled reminders | `hrms` + **custom** | Number cards, workspace, notification docs |

## Payroll pipeline (native)

```
Employee
  → Salary Structure (+ Assignment)
  → Attendance / Leave / LOP
  → Payroll Entry
  → Salary Slip (earnings, deductions, statutory via india_payroll)
  → Submit (idempotent; no duplicate GL)
  → Journal Entry / Payment Entry
  → Employee Payslip (PDF / email)
```

Mid-month join/exit, arrears, OT, loans, advances, and FnF use HRMS payroll APIs; custom code only orchestrates and validates.

## Security model

| Role | Scope |
|---|---|
| Super Admin | All companies (System Manager bridge) |
| HR Admin | Company HR setup + employee master |
| HR Manager | Approvals, policies, reports |
| HR Executive | Day-to-day HR docs for assigned company/dept |
| Payroll Admin | Salary structures, slips, payroll entry |
| Finance Manager | Accounting postings, loan GL |
| Department Manager | Team attendance/leave/expense |
| Reporting Manager | Direct reports only |
| Employee | Own ESS records |

Sensitive fields (bank account, salary, tax) use `permlevel` ≥ 1 with Payroll Admin / Finance / HR Admin only.

## Integration points

- **Accounting** — Salary Slip → Journal Entry (HRMS); Expense Claim → Payment/Journal.
- **Assets** — Asset Movement / assignment on issue & return.
- **Workspace shell** — Optional read-only portal calling Frappe REST once site is live; never a second payroll engine.

## Non-goals

- Forking or patching `hrms` / `india_payroll` source in this repo.
- Replacing Desk with a parallel CRUD stack for standard DocTypes.
- Hard-coding statutory rates in Python; rates live in configurable, effective-dated masters.
