# HRMS Payroll Validation

**Employee:** HR-EMP-00001 Asha Verma  
**Period:** 2026-12-01 → 2026-12-31  
**Slip:** `Sal Slip/HR-EMP-00001/00001` (Submitted)  
**Payroll Entry:** `HR-PRUN-2026-00001`

## Manual expected vs actual

| Check | Expected | Actual | Result |
|---|---|---|---|
| Basic | 30,000 | 30,000 | PASS |
| HRA | 12,000 | 12,000 | PASS |
| Gross | 42,000 | 42,000 | PASS |
| Provident Fund | 3,600 (12% of Basic) | 3,600 | PASS |
| Total deduction | 3,600 | 3,600 | PASS |
| Net | 38,400 | 38,400 | PASS |
| Payment days | 31 | 31 | PASS |
| Working days | 31 | 31 | PASS |
| LOP | 0 | 0 | PASS |
| Gross − Ded = Net | 42,000 − 3,600 = 38,400 | 38,400 | PASS |

## Accounting reconciliation

| Journal Entry | Remark | Debit | Credit | Matches |
|---|---|---|---|---|
| ACC-JV-2026-00001 | Accrual salaries Dec 2026 | 42,000 | 42,000 | Gross |
| ACC-JV-2026-00002 | Payment of salaries Dec 2026 | 38,400 | 38,400 | Net |

Debit = Credit on both vouchers. **PASS**

## Controls verified

- Duplicate overlapping Payroll Entry blocked (`overrides/payroll_entry.validate`)
- Payroll Entry Approval workflow active (maker → finance checker)
- Employee cannot create Payroll Entry (`test_employee_cannot_create_payroll_entry`)
- Submitted slip not silently rewritten (amend/cancel path only — native)

## Scenarios not yet run on this site

| Scenario | Status |
|---|---|
| Mid-month joining proration | NOT RUN (demo joined earlier; payment_days full) |
| Exit proration / FnF | NOT RUN (no FnF document) |
| Salary revision arrears | NOT RUN (Arrear DT unused) |
| Unapproved overtime | NOT RUN (Overtime Slip unused) |
| Multi-employee PE batch | NOT RUN (1 slip) |
| Tax regime projection | PARTIAL (DocTypes present; no declaration) |

Automated: `TestEnterpriseValidation.test_payroll_slip_math_reconciles`, `test_payroll_accounting_totals`.
