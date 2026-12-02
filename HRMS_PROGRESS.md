# HRMS Progress Log

## Phase 0 — Environment analysis (complete)

- [x] Identified sparse repo (islands only); no in-tree Python `erpnext` package
- [x] Confirmed Frappe `17.0.0-dev` / ERPNext develop / HRMS `17.0.0-dev` / India Payroll `16.0.1` (develop)
- [x] Started MariaDB 11.8.10 + Redis; Pilot bench `automystics-hrms` on `:8001`
- [x] Site `hrms.localhost` with apps: frappe, erpnext, hrms, india_payroll, automystics_hrms
- [x] Architecture / requirements / test / known-issues docs

## Phase 1 — Custom app foundation (complete for gaps)

- [x] Scaffold `automystics_hrms` (linked into this repo)
- [x] Roles: Super Admin, HR Admin, HR Executive, Payroll Admin, Finance Manager, Department Manager, Reporting Manager (+ native HR/Employee/Payroll Manager)
- [x] DocTypes: Employee Login History, Employee Location Consent, Authorised Work Location, Attendance Correction Request, Exit Clearance Checklist/Item
- [x] Hooks: check-in geofence+consent, payroll overlap guard, login/logout audit, daily leave expiry mail
- [x] Idempotent seed: company Automystics India Pvt Ltd, 2 employees, shift, holiday list, HQ geofence

### Smoke evidence (2026-12-02 IST)

- Consent submit → outside Delhi check-in **blocked**; Bengaluru HQ check-in **allowed**
- Attendance Correction Request submit → Employee Checkin created
- Leave Allocation + Leave Application draft (1 day)
- Exit Clearance Checklist submitted
- Login History row written

## Phase 2 — Organisation & Employee (native verified)

Native DocTypes present and seeded: Employee, Department, Designation, Company, Holiday List, Shift Type, Employee Onboarding/Promotion/Transfer/Separation.

## Phase 3 — Attendance, Shifts, Leave (native + custom corrections)

Native: Employee Checkin, Attendance, Shift Assignment/Type, Leave Type/Allocation/Application. Custom: Attendance Correction Request + geofence.

## Phase 4 — Payroll & India compliance (in progress)

- `hrms` payroll DocTypes present; `india_payroll` installed
- Duplicate payroll period guard in custom app
- Seed now creates holiday assignments, fiscal year, salary components/structure/assignments
- **Verified:** Salary Slip `Sal Slip/HR-EMP-00001/00001` submitted — Basic 30000 + HRA 12000 − PF 3600 → gross **42000**, net **38400**
- **Verified:** Payroll Entry `HR-PRUN-2026-00001` accrual → Journal Entry `ACC-JV-2026-00001` (debit **42000**, submitted), linked on Salary Slip
- **Verified:** Bank payout Journal Entry `ACC-JV-2026-00002` (debit **38400** net pay) submitted via Payroll Entry.make_bank_entry
- india_payroll statutory enablement UI still pending

## Phase 5 — ESS / Expenses / Loans / Recruitment / Performance / Training / Assets / Exit

- Native DocTypes verified present except **Loan / Loan Application** (optional Lending app)
- **Verified creates:** Expense Claim `HR-EXP-2026-00001`, Employee Advance `HR-EAD-2026-00001`, Job Opening `HR-OPN-2026-0001`, Training Program `Safety Induction`, Employee Separation `HR-EMP-SEP-2026-00001`, Exit Clearance Checklist
- Desk UI demo recorded (`hrms-desk-demo.mp4`) — salary slip/net pay/JEs/corrections/locations confirmed visually

## Phase 6 — Dashboards / Notifications / Permission hardening / E2E certification

- Daily leave allocation reminder scheduler added
- Role Custom DocPerm matrix installed
- Broader Desk dashboards + full permission matrix certification still in progress

## Branding / public assets (2026-12-02 IST)

- [x] Automystics logo, favicon, wordmark under `public/images/`
- [x] `app_logo_url` + `add_to_apps_screen` + `website_context` favicon/splash
- [x] Desk support CSS/JS includes (KI-010 list-view layout mitigation)
- [x] `ensure_asset_links` salvages Pilot `dist/`-only asset dirs and relinks all app `public/` trees
- [x] HTTP 200 for Frappe / ERPNext / HRMS / Automystics logos and Automystics CSS/JS

---

### Decisions

- Extend `hrms` + `india_payroll`; never duplicate payroll math in Node/workspace.
- Custom app only for Automystics gaps (audit, consent, geofence, corrections, exit checklist, roles, guards).
