# HRMS Screen Validation

Date: 2026-12-02 IST · Site `hrms.localhost:8001`

Legend: PASS / FAIL / PARTIAL / N/A

## Custom / Automystics surfaces

| Screen | Load | Data | Actions | Responsive | Notes |
|---|---|---|---|---|---|
| `/ess` (ESS portal) | PASS | PASS | PASS (IN/OUT, leave form, payslip links, access tab) | PASS (390/1280) | PWA manifest+SW present |
| `/hr-home` (Persona) | PASS | PASS | PASS (nav/pending links) | PASS | Persona from server API |
| Login branding | PASS | PASS | PASS | PASS | Automystics logo |
| Desk apps switcher | PASS | PASS | PASS | PASS | ERPNext/HR/Automystics logos |
| Employee list (Desk) | PASS | PASS | PASS | PARTIAL | 2/2 rows; KI-010 mitigated |
| Salary Slip form | PASS | PASS | PASS | PASS | Net ₹38,400 verified earlier |
| Journal Entry | PASS | PASS | PASS | PASS | Accrual + bank JEs |
| Attendance Correction list | PASS | PASS | PASS | PASS | DocType list loads |
| Authorised Work Location | PASS | PASS | PASS | PASS | HQ Bengaluru |
| Employee Login History | PASS | PASS | N/A (read) | PASS | Audit rows present |

## Native Desk routes (Admin shell load)

HTTP 200 Desk shell verified for: `/app/employee`, `/app/leave-application`, `/app/salary-slip`, `/app/payroll-entry`, `/app/attendance`, `/app/expense-claim`, `/app/employee-login-history`, `/app/attendance-correction-request`.

Full click-path certification of every native Frappe control is **out of scope for a single pass**; regressions tracked when Automystics hooks touch those DocTypes.

## Broken / incomplete (tracked)

| Screen | Issue | Gap ID |
|---|---|---|
| ESS profile photo | No in-portal camera upload | G-011 |
| Login GPS map report | No map UI | G-012 |
| Payroll Entry approval WF | No workflow | G-010 |
