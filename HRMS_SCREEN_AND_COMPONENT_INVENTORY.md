# HRMS Screen and Component Inventory

Focus: Automystics custom surfaces + critical native HR paths exercised on `hrms.localhost:8001`.  
Native Desk has hundreds of DocType forms; each is not individually GUI-certified here (see Master Gap honesty note).

| Screen / Component | Type | Backend | CRUD / action | Perms | Empty/loading | Refresh persists | Dup guard | Result | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| `/ess` Home | Screen | `ess.get_context` | Read | Employee | Yes | N/A | N/A | PASS | HTTP 200 |
| ESS Check-in | Button | `ess.check_in_out` | Create Checkin | Employee | N/A | Yes | Native unique ts +1s OUT | PASS | EMP-CKIN records |
| ESS Check-out | Button | `ess.check_in_out` | Create Checkin | Employee | N/A | Yes | +1s nudge | PASS | Live |
| ESS Leave apply | Form | `ess.apply_leave` | Create Leave Application | Employee | Yes | Yes | Native | PASS | Leave Application ≥1 |
| ESS Payslips tab | List | `get_context` slips | Read | Employee | Empty OK | Yes | N/A | PASS | Shows net |
| ESS Access history | List | `list_login_history` | Read | Employee | Empty OK | Yes | N/A | PASS | Login History ≥1 |
| ESS Policies | API | `list_policies` / `acknowledge_policy` | Read/Create Ack | Employee | Empty OK | Yes | Unique emp+policy+ver | PASS | API |
| `/hr-home` | Screen | `persona.get_dashboard` | Read KPIs | Role-scoped | Yes | N/A | N/A | PASS | Admin+Employee |
| Desk Employee list | Screen | ORM | CRUD | Role | — | Yes | Naming series | PASS | 2 employees |
| Desk Attendance | Screen | ORM | CRUD | Role | — | Yes | — | PASS | ≥1 Present |
| Desk Leave Application | Form+WF | Workflow | Submit/Approve | Emp/Mgr | — | Yes | WF | PASS | WF active |
| Attendance Correction | Form+WF | Custom DT | Submit/Approve | Emp/Mgr | — | Yes | — | PASS | WF |
| Expense Claim | Form+WF | Native | Approve | Emp/Finance | — | Yes | — | PASS | WF |
| Payroll Entry | Form+WF | Native+WF | Maker-checker | Payroll/Finance | — | Yes | Overlap guard | PASS | WF + JE |
| Salary Slip | Form | Native | Submit | Payroll | — | Yes | — | PASS | Math reconcile |
| Company Policy | Form | Custom | CRUD | HR | — | Yes | Unique title | PASS | 3 policies |
| Policy Acknowledgement | Form | Custom | Create | Emp/HR | — | Yes | Dup block | PASS | Validate |
| Approval Delegation | Form | Custom | CRUD | Emp/Mgr/HR | — | Yes | Same-user block | PASS | Test |
| HR Integration Registry | Form | Custom | CRUD | HR/Payroll | — | Yes | Unique name | PASS | 5 rows |
| Data Retention Policy | Form | Custom | CRUD | HR Admin | — | Yes | — | PASS | 3 policies |
| Report: Attendance Exceptions | Report | Script Report | Read | HR | Empty OK | N/A | N/A | PASS | Duplicate IN/OUT rows |
| Ops status | API | `ops.get_ops_status` | Read | HR Admin+ | — | N/A | N/A | PASS | Role gate test |
| Login ≠ Attendance | Policy | `auth.py` | Session hooks | All | N/A | N/A | N/A | PASS | Unit test |

## Not inventoried exhaustively

All remaining native HR Desk DocType list/form/report screens inherit Frappe CRUD. Marked IMPLEMENTED at DocType level in master gap; UI button-level certification deferred except paths above.
