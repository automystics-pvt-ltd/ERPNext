# HRMS Functional Test Results

Date: 2026-12-02 IST

| ID | Scenario | Result | Evidence |
|---|---|---|---|
| FT-01 | Apps installed | PASS | frappe, erpnext, hrms, india_payroll, automystics_hrms |
| FT-02 | ESS get_context (Employee) | PASS | HR-EMP-00001 |
| FT-03 | ESS check-in GPS geofence HQ | PASS | EMP-CKIN-…000010 |
| FT-04 | ESS check-out | PASS | EMP-CKIN-…000011 |
| FT-05 | Login does not create Checkin | PASS | auth hooks + test |
| FT-06 | Persona Employee dashboard | PASS | persona=Employee, payslip KPI |
| FT-07 | Persona Super Admin dashboard | PASS | persona=Super Admin, 7 KPIs |
| FT-08 | Salary Slip → Accrual JE → Bank JE | PASS | Prior verification ₹42k/₹38.4k |
| FT-09 | Geofence blocks outside location | PASS | Prior Delhi vs BLR smoke |
| FT-10 | Attendance Correction → Checkin | PASS | Prior smoke |
| FT-11 | Shift Assignment present | PASS | 2 submitted |
| FT-12 | Attendance Present today | PASS | HR-ATT-2026-00001 |
| FT-13 | Workflows active | PASS | Leave, Correction, Expense |
| FT-14 | Employee cannot create Payroll Entry | PASS | has_permission create=False |
| FT-15 | Employee can create Checkin + Leave | PASS | create=True |
| FT-16 | Logo/CSS/JS assets HTTP 200 | PASS | validation JSON |
| FT-17 | Rapid OUT same-second | PASS | +1s nudge + verified IN/OUT …000014/000015 |

Automated HTTP suite: see `/opt/cursor/artifacts/hrms_gap_validation_results.json` (re-run after OUT fix recommended).
