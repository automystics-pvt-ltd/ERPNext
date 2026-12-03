# CRM Workflow Matrix

**Date:** 2026-12-03 (Asia/Calcutta)  
**Engine:** Frappe Workflow (no custom state machine for approvals)

Legend: **Planned** = Phase 2 design · **Live** = active on production

| Workflow name | DocType | States (draft) | Phase | Status |
|---|---|---|---|---|
| Automystics Quotation Approval | Quotation | Draft → Pending Approval → (Pending Finance if discount ≥ 10%) → Approved / Rejected | 4 | Live (seeded) |
| Opportunity Commercial Hold | Opportunity | optional; prefer status + sales_stage | 4 | Deferred (stage sync + lost reason instead) |
| Automystics Contract Approval | Contract | Draft → Pending Approval → Approved (submit) / Rejected | 4 | Live (seeded) |
| Automystics Project Lifecycle | Project | Planning → Active → On Hold → Completed → Closed / Cancelled (docstatus 0; status synced) | 5 | Live (seeded) |
| Project Budget Override | Project / Budget note | Request → Approved / Rejected | 7 | Planned |
| Automystics Timesheet Approval | Timesheet | Draft → Pending Approval → Approved / Rejected | 6 | Live (seeded) |
| Automystics Resource Allocation Approval | Resource Allocation | Draft → Pending Approval → Approved / Rejected | 6 | Live (seeded) |
| Automystics Project Change Approval | Project Change Request | Draft → Pending → (Finance if cost&gt;0) → Approved / Rejected | 9 | Live (seeded) |
| Deliverable Acceptance | Project Deliverable | Pending → In Review → Accepted / Rework (field-driven) | 8 | Live |

### Existing (HR — do not collide)

| Workflow | DocType | Status |
|---|---|---|
| Leave Application Approval | Leave Application | Live |
| Expense Claim Approval | Expense Claim | Live |
| Attendance Correction Approval | Attendance Correction Request | Live |

### Notification companions (Phase 3+)

| Event | Channel |
|---|---|
| New Lead / assignment | Email + in-app |
| Follow-up due | Email + in-app |
| Quotation pending approval | in-app |
| Task overdue / blocked | Email + in-app |
| Budget threshold | Email |
| Contract expiry | Email |
| SLA breach | Email + in-app |
| Timesheet pending | in-app |

All Notification documents must be idempotent (no duplicate spam on remigrate).
