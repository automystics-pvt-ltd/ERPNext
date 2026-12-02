# HRMS Security Audit

**Date:** 2026-12-02 (Asia/Calcutta) · Site `hrms.localhost`

| Test | Method | Result | Notes |
|---|---|---|---|
| Direct URL `/ess` as Guest | HTTP | Redirect/auth | Login required |
| ESS API as Guest | `ess.get_context` | FAIL closed | AuthenticationError |
| Ops API as Guest | `ops.get_ops_status` | FAIL closed | PermissionError |
| Employee create Payroll Entry | `has_permission` as asha.verma | DENIED | PASS |
| Employee create Salary Slip | `has_permission` | DENIED | PASS |
| Employee read own Salary Slip | `has_permission` read | ALLOWED | PASS |
| Salary Slip list as employee | get_all count | 1 (own) | PASS (UP seeded) |
| Cross-company | Only 1 company | N/A partial | Need 2nd company for full test |
| Cross-department | User Permission packs | PARTIAL | Company+Employee UP; dept packs TBD |
| Employee→employee data | User Permission on Employee | SEEDED | apply_to_all_doctypes for Company |
| Bank/salary exposure | Role matrix | Payroll/Finance/HR Admin write | Field permlevels not exhaustive |
| Confidential docs | File perms native | RELIES ON FRAPPE | Attach on Employee |
| Session expiry | Frappe session | NATIVE | Standard |
| Multi-login sessions | Frappe | NATIVE | Standard |
| CSRF | Frappe `use_json_request_body` | ON | hooks |
| Input validation | DocType validate | Custom + native | Geofence, delegation, policy |
| File upload security | Frappe File | NATIVE | ESS camera still open |
| Export permissions | Custom DocPerm export flags | Role-based | PASS matrix |
| Audit log tampering | Error Log / Version | System Manager | Error Log table restored after migrate |
| Login ≠ Attendance | Session hooks | PASS | Unit test |
| Policy acknowledgement IP | Captured on insert | PASS | |

## Residual risks

1. Field-level permlevels on bank account / salary fields not exhaustively set.  
2. Second company isolation not demonstrated.  
3. Grievance confidentiality relies on role DocPerm; no private flag automation.  
4. Biometric device credentials must never be stored in Integration Registry notes in production.
