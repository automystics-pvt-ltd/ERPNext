# HRMS Requirements Checklist

Status legend: `N` native (hrms/erpnext/india_payroll) · `C` custom app · `I` integration/config · `-` not started · `~` in progress · `✓` tested end-to-end

## 1. Platform

| ID | Requirement | Owner | Status |
|---|---|---|---|
| P1 | Frappe 17 + ERPNext 17 bench | platform | ✓ |
| P2 | Install `hrms` without core forks | platform | ✓ |
| P3 | Install `india_payroll` | platform | ✓ |
| P4 | Custom app `automystics_hrms` | C | ✓ |
| P5 | Multi-company enabled | N/I | ~ |

## 2. Employee lifecycle

| ID | Requirement | Owner | Status |
|---|---|---|---|
| E1 | Employee profiles | N | - |
| E2 | Onboarding | N + C checklist | - |
| E3 | Documents / attachments | N | - |
| E4 | Employment history | N | - |
| E5 | Promotions / transfers | N | - |
| E6 | Separation / exit | N + C FnF checklist | - |

## 3. ESS

| ID | Requirement | Owner | Status |
|---|---|---|---|
| S1 | Profile / photo / bio updates | N | - |
| S2 | Attendance & leave self-service | N | - |
| S3 | Payslip download | N | - |
| S4 | Expenses & requests | N | - |

## 4. Organisation

| ID | Requirement | Owner | Status |
|---|---|---|---|
| O1 | Company / Branch / Department / Designation | N | - |
| O2 | Reporting hierarchy | N | - |
| O3 | Employee directory | N + C | - |

## 5. Attendance & shifts

| ID | Requirement | Owner | Status |
|---|---|---|---|
| A1 | Check-in / out | N | - |
| A2 | Shifts, rotational, night, weekly off | N | - |
| A3 | Auto attendance | N | - |
| A4 | Overtime / late / missing punch | N + C workflow | - |
| A5 | Corrections with approval | N + I | - |

## 6. Leave

| ID | Requirement | Owner | Status |
|---|---|---|---|
| L1 | Types, allocation, accrual, balance | N | - |
| L2 | Application + approval | N | - |
| L3 | Encashment | N | - |
| L4 | Holiday list | N | - |

## 7. Payroll & India compliance

| ID | Requirement | Owner | Status |
|---|---|---|---|
| Pay1 | Salary structure (monthly/annual) | N | - |
| Pay2 | Fixed + formula components | N | - |
| Pay3 | Mid-month join/exit | N | - |
| Pay4 | LOP / paid leave | N | - |
| Pay5 | OT, incentives, arrears, revisions | N | - |
| Pay6 | Loans / advances deduction | N | - |
| Pay7 | PF, ESI, PT, LWF | india_payroll | - |
| Pay8 | TDS / regimes / gratuity | india_payroll + N | - |
| Pay9 | Configurable effective-dated rates | india_payroll + C fixtures | - |
| Pay10 | Idempotent GL posting | N + C guard | - |
| Pay11 | Payslip PDF / email | N | - |
| Pay12 | FnF settlement | N + C | - |

## 8. Adjacent HR

| ID | Requirement | Owner | Status |
|---|---|---|---|
| X1 | Expenses & reimbursements | N | - |
| X2 | Loans & advances | N | - |
| X3 | Recruitment | N | - |
| X4 | Performance / KPIs | N | - |
| X5 | Training | N | - |
| X6 | Asset allocation / return | N | - |

## 9. Security, audit, UX

| ID | Requirement | Owner | Status |
|---|---|---|---|
| Sec1 | Role pack (9 roles) | C | - |
| Sec2 | Company / dept / employee User Permissions | I | - |
| Sec3 | Salary / bank field permlevels | I | - |
| Sec4 | Login/logout history | C | - |
| Sec5 | Authorised location + consent | C | - |
| Sec6 | Audit trail (Frappe Version + custom) | N + C | - |
| Sec7 | Workflows for leave/expense/loan/payroll | I | - |
| UX1 | Dashboards (HR/Admin/Manager/Finance/Employee) | N + C | - |
| UX2 | Reports + Excel/PDF | N | - |
| UX3 | Notifications & schedulers | N + C | - |
| UX4 | Responsive Desk / HR portal | N | - |

## Acceptance gate

A row may be marked `✓` only after CRUD + permission + business-rule + (where applicable) accounting tests pass on a live site. Dummy UI alone is not acceptance.
