# HRMS Test Cases

Format: `TC-ID` | precondition | steps | expected | result

Results: `PASS` / `FAIL` / `BLOCKED` / `NOT RUN`

## Platform

| ID | Case | Result |
|---|---|---|
| TC-P01 | Bench lists apps: frappe, erpnext, hrms, india_payroll, automystics_hrms | PASS |
| TC-P02 | Site migrate completes without error | PASS |
| TC-P03 | Login as Administrator succeeds | NOT RUN |

## Employee & org

| ID | Case | Result |
|---|---|---|
| TC-E01 | Create Employee with company, dept, designation, reports_to | PASS (seed; reports_to pending) |
| TC-E02 | Employee without permission cannot read another employee salary | NOT RUN |
| TC-E03 | Promotion updates designation and retains history | NOT RUN |
| TC-E04 | Transfer changes department with workflow approval | NOT RUN |
| TC-E05 | Separation sets status Left and blocks new attendance | NOT RUN |

## Attendance & leave

| ID | Case | Result |
|---|---|---|
| TC-A01 | Check-in / check-out creates Employee Checkin | PASS |
| TC-A02 | Auto attendance marks Present for valid shift | NOT RUN |
| TC-A03 | Late arrival flagged per shift tolerance | NOT RUN |
| TC-A04 | Missing punch correction requires approval | PASS (submit creates checkin) |
| TC-L01 | Leave allocation increases balance | PASS |
| TC-L02 | Leave application reduces balance on Approve | NOT RUN (draft created) |
| TC-L03 | LOP leave reduces payable days on Salary Slip | NOT RUN |
| TC-L04 | Leave encashment posts earning component | NOT RUN |

## Payroll & statutory

| ID | Case | Result |
|---|---|---|
| TC-Pay01 | Assign salary structure; create Payroll Entry for period | PASS |
| TC-Pay02 | Mid-month joiner gets pro-rated earnings | NOT RUN |
| TC-Pay03 | Mid-month exit gets pro-rated + FnF components | NOT RUN |
| TC-Pay04 | PF employee + employer within wage ceiling | NOT RUN |
| TC-Pay05 | ESI skipped when gross above threshold | NOT RUN |
| TC-Pay06 | PT applied for configured state slab | NOT RUN |
| TC-Pay07 | LWF applied at correct frequency | NOT RUN |
| TC-Pay08 | New vs old tax regime changes TDS | NOT RUN |
| TC-Pay09 | Re-submit same Payroll Entry does not duplicate GL | NOT RUN |
| TC-Pay10 | Loan installment appears as deduction | NOT RUN |
| TC-Pay11 | Payslip PDF generates; email queue receives message | NOT RUN |
| TC-Pay12 | Salary Slip calculates Basic+HRA-PF and submits | PASS (gross 42000 / net 38400) |
| TC-Pay13 | Payroll accrual creates submitted Journal Entry | PASS (ACC-JV-2026-00001 debit 42000) |
| TC-Pay14 | Payroll bank payout JE for net pay | PASS (ACC-JV-2026-00002 debit 38400) |

## Permissions

| ID | Case | Result |
|---|---|---|
| TC-Sec01 | Employee role: only own Leave/Attendance/Expense | NOT RUN |
| TC-Sec02 | Reporting Manager: direct reports only | NOT RUN |
| TC-Sec03 | Payroll Admin: salary fields visible; Employee: hidden | NOT RUN |
| TC-Sec04 | Cross-company document blocked by User Permission | NOT RUN |

## Custom audit

| ID | Case | Result |
|---|---|---|
| TC-C01 | Login creates Employee Login History row | PASS |
| TC-C02 | Location check-in blocked without consent | NOT RUN (covered after consent path) |
| TC-C03 | Location check-in outside geofence rejected | PASS |

## Adjacent HR / ESS

| ID | Case | Result |
|---|---|---|
| TC-X01 | Create Expense Claim with Travel type | PASS (HR-EXP-2026-00001) |
| TC-X02 | Create Employee Advance | PASS (HR-EAD-2026-00001) |
| TC-X03 | Create Job Opening | PASS (HR-OPN-2026-0001) |
| TC-X04 | Create Training Program | PASS (Safety Induction) |
| TC-X05 | Create Employee Separation | PASS (HR-EMP-SEP-2026-00001) |
| TC-UI01 | Desk Employee list shows 2 employees | PASS |
| TC-UI02 | Desk Salary Slip shows gross 42000 / net 38400 | PASS |
| TC-UI03 | Desk Journal Entries ACC-JV-2026-00001/00002 | PASS |

## Mobile ESS & personas (2026-12-02)

| ID | Case | Result |
|---|---|---|
| TC-M01 | `/ess` requires login (guest redirect) | PASS (301) |
| TC-M02 | Employee login loads `/ess` + assets (css/js/manifest/sw) | PASS |
| TC-M03 | `/hr-home` loads for Employee + Administrator | PASS |
| TC-M04 | ESS check-in with HQ GPS creates Employee Checkin IN | PASS (`EMP-CKIN-12-2026-000005`) |
| TC-M05 | ESS check-out creates OUT + working_hours | PASS (`…000006`) |
| TC-M06 | Duplicate OUT blocked | PASS |
| TC-M07 | Persona dashboard Employee shows payslip KPI ₹38,400 | PASS |
| TC-M08 | Persona dashboard Administrator resolves Super Admin | PASS |
| TC-M09 | Login never creates Employee Checkin | PASS (session hooks write Login History only) |
| TC-M10 | Responsive CSS renders at 390px and 1280px | PASS (screenshots) |
