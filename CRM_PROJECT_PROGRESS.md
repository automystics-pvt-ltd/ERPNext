# CRM + Project Management Progress

**Updated:** 2026-12-03 (Asia/Calcutta)  
**Branch:** `cursor/crm-project-architecture-6d7e`

| Phase | Name | Status | Notes |
|---|---|---|---|
| 1 | Existing ERPNext / Frappe audit | **Complete** | Live bench inventory; four audit docs |
| 2 | Architecture design / `automystics_crm` scaffold | **Complete** | App + design docs; staging install |
| 3 | Lead generation and CRM | **Complete** | CF, duplicates, web form, API, assignment, notifications, aging |
| 4 | Sales pipeline, quotations, contracts | **Complete** | Stages, Opp/Contract CF, Quotation+Contract WF, expiry notify, conversion guards |
| 5 | Project planning and tasks | **Complete** | SO→Project, lifecycle WF, task gates/deps, industry templates, milestones API |
| 6 | Resource allocation and timesheets | Not started | |
| 7 | Budget, procurement, finance | Not started | |
| 8 | Delivery and customer portal | Not started | |
| 9 | Risk, change, support, SLA | Not started | |
| 10 | Dashboards, reports, automation | Not started | |
| 11 | Security, permissions, multi-tenant | Not started | |
| 12 | Hostinger deployment prep | Not started | |
| 13 | E2E testing and production readiness | Not started | |

## Phase 5 completion record

**Completed functionality:**

- Idempotent Project from Sales Order (`on_submit` + API `create_from_sales_order`); links Opportunity/Contract when resolvable
- Workflow `Automystics Project Lifecycle` (Planning → Active → On Hold → Completed → Closed / Cancelled); syncs native `status`
- Hold/Cancel reason Custom Fields; block complete/close while open tasks remain
- Task acceptance gates + `custom_dependency_type` (FS/SS/FF/SF) on Task Depends On; cycle detection
- Project Types + templates: Automystics — IT Services / Networking / CCTV / Solar EPC
- API `get_milestones_and_blockers`; Desk Project headline panel + SO “Ensure Project” button
- Island Vue rebuild deferred (native overview already has Needs Attention); API ready for Phase 10 card

**DocTypes created:** none (templates/types/tasks are masters)

**API:** `create_from_sales_order`, `get_milestones_and_blockers`

**Tests:** local unittest task_utils + scaffold; staging migrate + smoke

## Phase 4 completion record

**Completed functionality:**

- Seeded Sales Stage masters (Discovery → Closed Won/Lost)
- Opportunity / Contract / Project commercial Custom Fields
- Quotation + Contract Workflows; expiry / pending notifications
- Conversion guards (lost reason, duplicate Project, high-discount Quotation)

**Outstanding:** Persist compose mount before production (KI-01)
