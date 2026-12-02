# HRMS Workflow Validation

Date: 2026-12-02 IST

## Installed Automystics workflows

| Workflow | Document Type | States | Approvers | Active |
|---|---|---|---|---|
| Leave Application Approval | Leave Application | Pending → Approved/Rejected | Reporting Manager, HR Manager, HR Admin | Yes |
| Attendance Correction Approval | Attendance Correction Request | Pending → Approved/Rejected | Reporting Manager, HR Manager, HR Admin | Yes |
| Expense Claim Approval | Expense Claim | Pending → Approved/Rejected | Reporting Manager, Department Manager, Finance Manager | Yes |

Source: `automystics_hrms.setup.workflows.ensure_workflows` (runs on migrate/install/seed).

## End-to-end business paths

| Path | Status | Notes |
|---|---|---|
| Employee → Check-in → Check-out → Attendance | PASS | Attendance row created; shift assignments required |
| Leave Application draft | PASS | HR-LAP-2026-00001 open; WF now available for Approve |
| Attendance Correction submit → Checkin | PASS | Custom DocType on_submit |
| Expense Claim create | PASS | HR-EXP-2026-00001; WF available |
| Payroll Entry → Slip → Accrual JE → Bank JE | PASS | Duplicate period guard on Payroll Entry |
| Separation → Exit Clearance | PASS | Checklist DocType submitted in prior smoke |
| Payroll Entry multi-level WF | OPEN | G-010 |

## Guards

- Payroll Entry overlap validation (`overrides/payroll_entry.py`)
- Geofence + consent on Employee Checkin validate
- ESS duplicate open-IN / orphan-OUT checks
