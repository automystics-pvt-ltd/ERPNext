# HRMS Test Results

**Run:** 2026-12-02 (Asia/Calcutta) · `bench --site hrms.localhost run-tests --app automystics_hrms`  
**Log:** `/opt/cursor/artifacts/enterprise_tests.log`

## Automated (`automystics_hrms`)

| Suite | Case | Result |
|---|---|---|
| TestEnterpriseValidation | test_delegation_rejects_same_user | PASS |
| TestEnterpriseValidation | test_employee_cannot_create_payroll_entry | PASS |
| TestEnterpriseValidation | test_employee_salary_slip_scoped | PASS |
| TestEnterpriseValidation | test_enterprise_seed_idempotent | PASS |
| TestEnterpriseValidation | test_payroll_accounting_totals | PASS |
| TestEnterpriseValidation | test_payroll_slip_math_reconciles | PASS |
| TestHRMSGapValidation | test_attendance_exceptions_report | PASS |
| TestHRMSGapValidation | test_duplicate_payroll_guard_hook_registered | PASS |
| TestHRMSGapValidation | test_enterprise_doctypes_exist | PASS |
| TestHRMSGapValidation | test_ess_context_requires_login | PASS |
| TestHRMSGapValidation | test_login_does_not_create_checkin | PASS |
| TestHRMSGapValidation | test_ops_status_permission | PASS |
| TestHRMSGapValidation | test_persona_dashboard_admin | PASS |
| TestHRMSGapValidation | test_required_doctypes_exist | PASS |
| TestHRMSGapValidation | test_workflows_active | PASS |
| TestAutomysticsHRMS | test_geofence_blocks_remote_checkin | PASS |
| TestAutomysticsHRMS | test_haversine_same_point | PASS |
| TestAutomysticsHRMS | test_payroll_overlap_guard | PASS |

**Summary: 18/18 OK** (after seed `from_date` ≥ joining date fix).

## Live functional probes

| Probe | Result | Evidence |
|---|---|---|
| Workflows active (4) | PASS | Leave, Correction, Expense, Payroll Entry |
| Company Policy seed (3) | PASS | Code of Conduct, Leave, Attendance |
| Integration registry (5) | PASS | enterprise_seed_result.json |
| User Permissions | PASS | count=2 |
| Branch HQ - Bengaluru | PASS | Linked |
| Attendance Exceptions report | PASS | Duplicate IN/OUT for Asha |
| Ops status | PASS | Lists unconfigured integrations |
| Payroll JE reconcile | PASS | 42000 / 38400 |
| ESS check-in/out (prior) | PASS | EMP-CKIN series |

## Manual / GUI

Prior responsive shots under `/opt/cursor/artifacts/ess_*.png`. Full Desk button matrix not re-run this pass.
