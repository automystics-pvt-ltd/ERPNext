# HRMS Master Gap Analysis

**Audit date:** 2026-12-02 (Asia/Calcutta)  
**Site:** `hrms.localhost:8001` — Frappe/ERPNext/HRMS 17 + `india_payroll` + `automystics_hrms`  
**Method:** Live DocType inventory, workflow/permission probes, payroll JE reconciliation, ESS/API checks. No mock data.

## Spec interpretation

The prompt references “28 sections” without an enumerated 1–28 title list. This matrix covers:

1. **REQ-01 … REQ-18** — original Complete HRMS Features  
2. **ENT-01 … ENT-18** — Section B enterprise features  
3. Process gates **A–K** (cross-check, FE↔BE, payroll, workflow, security, performance, UI inventory, completion gate, deliverables)

Status values: `NOT STARTED` · `IN PROGRESS` · `BLOCKED` · `IMPLEMENTED` · `TESTING` · `VERIFIED` · `FAILED`  
Classification: Fully / Partial / UI-only / Backend-only / Not integrated / Not implemented / Defective

---

## A. Original 18 domains

| ID | Domain | Classification | Status | Evidence / owner |
|---|---|---|---|---|
| REQ-01 | Employee Management | Fully (native) + custom exit checklist | VERIFIED | Employee, Onboarding, Promotion, Transfer, Separation present; Exit Clearance Checklist custom |
| REQ-02 | Employee Self-Service | Partial | TESTING | `/ess` check-in/out, leave, payslips, access, policy list API; camera upload still open |
| REQ-03 | Organisation | Partial | IMPLEMENTED | Company, Dept, Designation, Branch (seeded HQ), hierarchy; single company demo |
| REQ-04 | Attendance | Partial | VERIFIED | Checkin, geofence, corrections, Shift Assignment, Attendance Exceptions report; biometric device not configured |
| REQ-05 | Leave | Partial | VERIFIED | Types, Allocation, Application, Encashment DocTypes + WF; Leave Policy Assignment count=0 on site |
| REQ-06 | Shift Management | Fully (native) | VERIFIED | Shift Type/Assignment/Request/Schedule present; General Shift seeded |
| REQ-07 | Payroll | Partial | VERIFIED | Structure→Slip→Accrual JE→Bank JE; Payroll Entry WF added; arrears/withholding DocTypes unused |
| REQ-08 | India Compliance | Partial | IMPLEMENTED | `india_payroll` installed; Payroll Settings statute toggles seeded; registration numbers blank (ops) |
| REQ-09 | Payslips | Fully (native+ESS) | VERIFIED | Print formats + ESS list; email distribution needs Email Account credentials |
| REQ-10 | Expenses & Reimbursements | Fully (native) | VERIFIED | Expense Claim + WF + JE hooks |
| REQ-11 | Loans & Advances | Partial | ACCEPTED | Employee Advance verified; Loan DocTypes require Lending app (KI-006) |
| REQ-12 | Recruitment | Backend present / data thin | IMPLEMENTED | Job Opening/Applicant/Offer/Interview/Staffing Plan/Job Requisition exist; Applicant count=0 |
| REQ-13 | Performance | Backend present | IMPLEMENTED | Appraisal/Goal/KRA DocTypes; no cycle run on site |
| REQ-14 | Training | Backend present | IMPLEMENTED | Training Program/Event/Result/Feedback |
| REQ-15 | Asset Management | Partial | IMPLEMENTED | Asset + Asset Request; Asset Assignment DT absent in this build |
| REQ-16 | Exit Management | Partial | IMPLEMENTED | Separation, Exit Interview, FnF Statement, Exit Clearance Checklist; FnF count=0 |
| REQ-17 | Dashboards & Reports | Partial | VERIFIED | `/hr-home` personas + Attendance Exceptions + ops API |
| REQ-18 | Notifications | Partial | IMPLEMENTED | Daily leave/missing-checkout/doc-expiry/ops digest; Email Account not configured |

---

## B. Enterprise features (ENT)

| ID | Feature | Classification | Status | Notes |
|---|---|---|---|---|
| ENT-01 | Multi-company HRMS | Partial | IMPLEMENTED | Native Company isolation; 1 company + Branch seeded; User Permissions for employee/company |
| ENT-02 | Employee lifecycle history | Fully (native) | IMPLEMENTED | Promotion/Transfer/Separation effective-dated DocTypes |
| ENT-03 | Workforce planning | Backend present | IMPLEMENTED | Staffing Plan + Job Requisition (0 records) |
| ENT-04 | Attendance device integration | Not configured | BLOCKED | Registry entry documents credential need; Checkin source=Biometric ready |
| ENT-05 | Attendance exception mgmt | Implemented (custom report) | VERIFIED | Report flags duplicate IN/OUT, unpaired, open corrections |
| ENT-06 | Advanced leave policies | Partial (native) | IMPLEMENTED | Leave Policy/Assignment/Encashment/Block List exist; not fully assigned on demo |
| ENT-07 | Payroll governance | Partial | VERIFIED | Maker-checker WF on Payroll Entry; duplicate-period guard; Payroll Correction DT native |
| ENT-08 | Payroll accounting | Fully (native path) | VERIFIED | Accrual JE ₹42,000 = gross; Bank JE ₹38,400 = net |
| ENT-09 | Tax & statutory governance | Partial | IMPLEMENTED | Tax Decl/Proof/Income Tax Slab/Form 16/TDS DocTypes; company regs blank |
| ENT-10 | Full & final settlement | Backend present | IMPLEMENTED | Full and Final Statement + clearance; no live FnF run |
| ENT-11 | Employee letters | Partial | IMPLEMENTED | Appointment Letter + Job Offer prints; AM Email Templates for confirmation/relieving/experience/promotion/transfer/revision |
| ENT-12 | Employee relations | Backend present | IMPLEMENTED | Employee Grievance + Grievance Type (0 records); confidentiality via role perms |
| ENT-13 | Policy management | Implemented (custom) | VERIFIED | Company Policy + Policy Acknowledgement + ESS APIs |
| ENT-14 | Data import/export | Fully (native) | IMPLEMENTED | Data Import DocType; exports via report permissions |
| ENT-15 | Data retention | Implemented (custom) | VERIFIED | Data Retention Policy + conservative login-history purge job |
| ENT-16 | Delegation | Implemented (custom) | VERIFIED | Approval Delegation DocType + `get_active_delegate` helper |
| ENT-17 | Integration management | Implemented (custom registry) | VERIFIED | HR Integration Registry; banking/biometric/email require external credentials |
| ENT-18 | Operational monitoring | Implemented (custom) | VERIFIED | `api.ops.get_ops_status` + daily ops digest |

---

## Priority open items

| ID | Priority | Item | Blocker |
|---|---|---|---|
| MG-001 | High | India statutory registration numbers + PT state | Ops credentials / legal config |
| MG-002 | High | SMTP Email Account | External credentials |
| MG-003 | High | Biometric/bank integrations | Vendor licence + credentials |
| MG-004 | Medium | Multi-company second legal entity + currencies | Business decision |
| MG-005 | Medium | ESS camera/profile upload | UX not wired |
| MG-006 | Medium | Physical iOS/Android farm | Environment |
| MG-007 | Medium | Leave Policy Assignment for all employees | Config |
| MG-008 | Low | Lending app for full loans | Optional upstream app |

## Honest acceptance

Native Frappe HR covers most domain DocTypes. Automystics custom app closes ESS, geofence, personas, corrections, exit checklist, enterprise policy/delegation/retention/integration/ops gaps, Payroll Entry WF, and User Permissions. **Not** claiming every native Desk control across hundreds of screens is GUI-certified. Critical payroll path, ESS attendance separation, and server-side employee restrictions are verified with live evidence.
