# CRM + Project Management Progress

**Updated:** 2026-12-03 (Asia/Calcutta)  
**Branch:** `main` (CRM merged via PR #10); post-merge smoke docs on `cursor/crm-post-merge-smoke-6d7e`

| Phase | Name | Status | Notes |
|---|---|---|---|
| 1 | Existing ERPNext / Frappe audit | **Complete** | |
| 2 | Architecture design / `automystics_crm` scaffold | **Complete** | |
| 3 | Lead generation and CRM | **Complete** | |
| 4 | Sales pipeline, quotations, contracts | **Complete** | |
| 5 | Project planning and tasks | **Complete** | |
| 6 | Resource allocation and timesheets | **Complete** | Resource Allocation DocType + TS WF + utilization report |
| 7 | Budget, procurement, finance | **Complete** | Budget CF, variance job, MR/PO project enforce, billing API |
| 8 | Delivery and customer portal | **Complete** | Project Deliverable + portal APIs (cost-stripped) |
| 9 | Risk, change, support, SLA | **Complete** | Project Risk/PCR + Issue SLA fields/jobs |
| 10 | Dashboards, reports, automation | **Complete** | Script reports + governance notifications + workspace |
| 11 | Security, permissions, multi-tenant | **Complete** | Matrix docs + portal isolation API + SECURITY_AUDIT_CRM |
| 12 | Hostinger deployment prep | **Complete** | Compose mount + deploy runbook for `automystics_crm` |
| 13 | E2E testing and production readiness | **Complete** | Staging migrate smoke; known gaps logged honestly |

## MVP closeout

Scoped MVP (P0–P2 commercial + delivery spine) is implemented in `automystics_crm` and **merged to `main` via PR #10** (2026-12-03 Asia/Calcutta). KI-01 mount applied. Post-merge fix-all smoke (2026-12-03 Asia/Calcutta): staging Lead→Opp→Quotation→SO→Project + portal cost-strip + over-alloc **PASS**; prod CRM install + leave-conflict **PASS** (`prod_login=200`). Dedicated **Project Management** Desk workspace + apps-screen tile (`/desk/project-management`) and `PROJECT_MANAGEMENT_GUIDE.md` added for discoverability. Remaining open: KI-04 Vue rebuild, KI-05 portal UX, KI-06/07 hardening.

## New DocTypes (Phases 6–9)

| DocType | Purpose |
|---|---|
| Resource Allocation | Employee × Project % with capacity + optional leave conflict |
| Project Risk | Risk register |
| Project Change Request | Submittable change with cost/schedule impact + WF |
| Project Deliverable | Acceptance / checklist deliverables |

## Key APIs

- `automystics_crm.api.project.*` (Phase 5)
- `automystics_crm.api.billing.create_project_invoice_draft` (Phase 7)
- `automystics_crm.api.portal.get_my_projects` / `get_project_portal_view` (Phase 8)
