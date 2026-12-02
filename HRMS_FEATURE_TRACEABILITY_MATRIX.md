# HRMS Feature Traceability Matrix

Maps every original + enterprise requirement to implementation, API, DocType, persona, and test.

| Req | Implementation | Backend API / path | DocType / entity | Persona | Test case | Status |
|---|---|---|---|---|---|---|
| REQ-01 Employee Mgmt | `hrms` + Exit Clearance | Desk CRUD | Employee, Onboarding, Promotion, Transfer, Separation, Exit Clearance Checklist | HR Admin/Exec | Manual Desk + `test_required_doctypes_exist` | VERIFIED |
| REQ-02 ESS | `www/ess` + `api/ess.py` | `get_context`, `check_in_out`, `apply_leave`, `list_*`, `acknowledge_policy` | Employee Checkin, Leave Application, Salary Slip, Login History, Company Policy | Employee | ESS HTTP + gap tests | TESTING |
| REQ-03 Organisation | Native Setup | Desk | Company, Branch, Department, Designation | HR Admin | Live counts | IMPLEMENTED |
| REQ-04 Attendance | Native + geofence override + report | `ess.check_in_out`, Checkin validate | Employee Checkin, Attendance, Authorised Work Location, Attendance Exceptions | Employee/HR | IN/OUT live + report execute | VERIFIED |
| REQ-05 Leave | Native + WF | `ess.apply_leave` | Leave Application/Type/Allocation/Policy/Encashment | Employee/Manager | WF active | VERIFIED |
| REQ-06 Shifts | Native | Desk | Shift Type/Assignment/Request/Schedule | HR | SA count=2 | VERIFIED |
| REQ-07 Payroll | Native + PE WF + guard | Payroll Entry submit | Payroll Entry, Salary Structure/Slip/Component | Payroll/Finance | `test_payroll_*` | VERIFIED |
| REQ-08 India Compliance | `india_payroll` + Payroll Settings seed | india_payroll hooks | Payroll Settings, Form 16, TDS*, Income Tax Slab | Payroll Admin | App installed; regs blank | IMPLEMENTED |
| REQ-09 Payslips | Native prints + ESS | `ess` payslip list | Salary Slip, Print Format | Employee | Slip ₹42k/₹38.4k | VERIFIED |
| REQ-10 Expenses | Native + WF | Desk | Expense Claim | Employee/Finance | WF Expense Claim Approval | VERIFIED |
| REQ-11 Advances | Native | Desk | Employee Advance | Employee/Payroll | Advance count≥1 | VERIFIED |
| REQ-12 Recruitment | Native | Desk | Job Opening/Applicant/Offer/Interview/Staffing Plan/Job Requisition | HR | DocTypes exist | IMPLEMENTED |
| REQ-13 Performance | Native | Desk | Appraisal, Goal, KRA | Manager/HR | DocTypes exist | IMPLEMENTED |
| REQ-14 Training | Native | Desk | Training Program/Event/Result/Feedback | HR | DocTypes exist | IMPLEMENTED |
| REQ-15 Assets | ERPNext Asset + Asset Request | Desk | Asset, Asset Request | HR/Admin | Partial | IMPLEMENTED |
| REQ-16 Exit | Native FnF + custom checklist | Desk | Employee Separation, Full and Final Statement, Exit Clearance Checklist | HR | DocTypes | IMPLEMENTED |
| REQ-17 Dashboards | `api/persona.py` + ops | `get_dashboard`, `get_ops_status` | — | All personas | `test_persona_dashboard_admin` | VERIFIED |
| REQ-18 Notifications | `tasks/daily.py` | Scheduler | Email Queue | HR Admin | Jobs registered | IMPLEMENTED |
| ENT-01 Multi-company | Native + User Permission seed | User Permission | Company, User Permission | Super Admin | UP count≥2 | IMPLEMENTED |
| ENT-02 Lifecycle history | Native | Desk | Promotion/Transfer/Separation | HR | DocTypes | IMPLEMENTED |
| ENT-03 Workforce planning | Native | Desk | Staffing Plan, Job Requisition | HR | DocTypes | IMPLEMENTED |
| ENT-04 Device integration | Registry + Checkin source | Import / vendor API | HR Integration Registry, Employee Checkin | HR Admin | Registry status Not Configured | BLOCKED |
| ENT-05 Attendance exceptions | Script Report | `attendance_exceptions.execute` | Report Attendance Exceptions | HR | `test_attendance_exceptions_report` | VERIFIED |
| ENT-06 Advanced leave | Native | Desk | Leave Policy* | HR | DocTypes | IMPLEMENTED |
| ENT-07 Payroll governance | WF + validate hook | Workflow Payroll Entry Approval | Payroll Entry, Payroll Correction | Payroll/Finance | `test_workflows_active` | VERIFIED |
| ENT-08 Payroll accounting | Native JE | Payroll Entry | Journal Entry | Finance | Accrual/Bank totals match slip | VERIFIED |
| ENT-09 Tax governance | india_payroll + tax DTs | Desk | Tax Decl/Proof, Income Tax Slab | Payroll | DocTypes | IMPLEMENTED |
| ENT-10 FnF | Native | Desk | Full and Final Statement | HR/Payroll | DocType | IMPLEMENTED |
| ENT-11 Letters | Appointment Letter + Email Templates | Email Template AM* | Appointment Letter, Email Template | HR | 6 AM templates | IMPLEMENTED |
| ENT-12 Relations | Native | Desk | Employee Grievance | HR | DocType | IMPLEMENTED |
| ENT-13 Policies | Custom | `ess.list_policies`, `acknowledge_policy` | Company Policy, Policy Acknowledgement | Employee/HR | Seed 3 policies | VERIFIED |
| ENT-14 Import/Export | Native Data Import | Desk | Data Import | HR Admin | DocType | IMPLEMENTED |
| ENT-15 Retention | Custom + daily job | `apply_data_retention_flags` | Data Retention Policy | HR Admin | 3 policies | VERIFIED |
| ENT-16 Delegation | Custom | `get_active_delegate` | Approval Delegation | Managers | `test_delegation_rejects_same_user` | VERIFIED |
| ENT-17 Integrations | Custom registry | Desk + ops | HR Integration Registry | HR/Payroll | 5 rows | VERIFIED |
| ENT-18 Ops monitoring | Custom API + digest | `ops.get_ops_status` | Error Log, Email Queue, RQ | HR Admin | `test_ops_status_permission` | VERIFIED |
