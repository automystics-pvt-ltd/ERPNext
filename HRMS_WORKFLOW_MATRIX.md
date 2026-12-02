# HRMS Workflow Matrix

| Workflow | DocType | Initial | Transitions | Roles | Reject | Notifications | Final | Related updates | Status |
|---|---|---|---|---|---|---|---|---|---|
| Leave Application Approval | Leave Application | Pending (0) | Approve→Approved (1); Reject→Rejected (1) | Reporting Manager, HR Manager, HR Admin | Yes | WF email off (use Notification DT) | Approved/Rejected | Leave Ledger on submit (native) | VERIFIED |
| Attendance Correction Approval | Attendance Correction Request | Pending (0) | Approve→Approved (1); Reject→Rejected (1) | Reporting Manager, HR Manager, HR Admin | Yes | Off | Approved/Rejected | Creates Checkin on submit (custom controller) | VERIFIED |
| Expense Claim Approval | Expense Claim | Pending (0) | Approve→Approved (1); Reject→Rejected (1) | Reporting Manager, Dept Manager, Finance Manager | Yes | Off | Approved/Rejected | Accounting on submit (native) | VERIFIED |
| Payroll Entry Approval | Payroll Entry | Draft Review (0) | Submit→Pending Finance (0); Approve→Approved (1); Reject→Rejected (0) | Payroll Admin/HR Admin → Finance/Accounts Manager | Yes | Off | Approved | Slips + JE via native PE; duplicate period blocked | VERIFIED |

## Delegation

`Approval Delegation` records temporary delegate users. Helper: `automystics_hrms.setup.enterprise.get_active_delegate`. Wire into Workflow “allowed” is configuration-time (assign roles / share); helper available for server scripts.

## Gaps

- Multi-level leave (Manager then HR) is single-step Approve today — extend states if org requires sequential.
- Native Notification documents for each WF transition not fully seeded (send_email_alert=0).
