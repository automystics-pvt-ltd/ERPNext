# CRM + Project Management Implementation Plan

**Date:** 2026-12-03 (Asia/Calcutta)  
**Depends on:** `CRM_PROJECT_ARCHITECTURE_AUDIT.md`, `EXISTING_MODULE_INVENTORY.md`, `CRM_PROJECT_GAP_ANALYSIS.md`  
**Tracker:** `CRM_PROJECT_PROGRESS.md`

---

## 0. Principles

1. **Extend native ERPNext** — Custom Fields, Property Setters, Workflows, Notifications, Assignment Rules, hooks, portals.  
2. **New DocTypes only for true gaps** — e.g. Project Risk, Project Change Request, Resource Allocation, Proposal (if needed).  
3. **New app `automystics_crm`** — separate from `automystics_hrms`; `required_apps`: `erpnext`, `hrms` (Employee).  
4. **No Frappe/ERPNext core edits.**  
5. **Backend validation for every business rule**; Desk UX is not security.  
6. **Real data only** in dashboards/reports.  
7. **Phase gates** — each phase ends with tests + progress doc update + PR.  
8. **SaaS-compatible** — company-aware code; tenant = site (Model B).

---

## Phase 1 — Audit (this delivery)

| Deliverable | Status |
|---|---|
| Architecture audit | Done |
| Module inventory | Done |
| Gap analysis | Done |
| Implementation plan | Done |
| Progress tracker | Seeded |

**Exit criteria:** Binding decisions recorded (reuse spine; no Frappe CRM; new custom app).

---

## Phase 2 — Architecture design (custom app skeleton)

| Work | Detail |
|---|---|
| Scaffold `automystics_crm` | hooks, modules.txt, patches.txt, pyproject pins `>=16,<18` |
| Docs | `CRM_PROJECT_ARCHITECTURE.md`, `CRM_REQUIREMENTS.md`, `CRM_FEATURE_TRACEABILITY.md`, `CRM_DATABASE_DESIGN.md` (logical ER on native + new) |
| Role seed design | Map brief roles → Role + Role Profile + DocPerm matrices |
| Workflow matrix draft | `CRM_WORKFLOW_MATRIX.md`, `APPROVAL_MATRIX.md` |
| Desk | Empty CRM Ops workspace linking native CRM/Projects |

**Tests:** `bench migrate` on staging site; app installs cleanly beside `automystics_hrms`.  
**Exit:** App installable; no DocType duplicates; design docs reviewed.

---

## Phase 3 — Lead generation and CRM

| Work | Detail |
|---|---|
| Lead Web Form + guest-safe API | Validated create; honeypot/rate limit |
| Sources / campaigns | Options + Campaign link; unhide UTM where needed |
| Assignment Rule + Notification | New lead, assignment, follow-up due |
| Duplicate detection | Email/phone normalize + warn/block config |
| Lead scoring / aging | Custom fields + daily job |
| Customer 360 workspace | Links to Opp/SO/Project/Issue/Communication |

**Reuse:** Lead, Contact, Address, Customer, Campaign.  
**Tests:** Create → assign → qualify → convert; duplicate blocked; portal/customer isolation N/A yet.  
**Exit:** Lead lifecycle operable with notifications.

---

## Phase 4 — Pipeline, quotations, contracts

| Work | Detail |
|---|---|
| Opportunity stages | Configurable sales_stage / Kanban; preserve native status for conversion |
| Competitor / stakeholder child tables | Custom fields |
| Quotation Workflow | Multi-level + discount threshold |
| Contract extensions | SLA, renewal date, expiry Notification |
| Proposal packaging | Attachments or lightweight Proposal DocType linked to Opportunity/Quotation |
| Conversion guards | No double Customer/Project from same Opp |

**Reuse:** Opportunity, Quotation, Sales Order, Contract.  
**Tests:** Stage moves with perms; quotation approve/reject; SO from quotation; Contract expiry job.  
**Exit:** Controlled commercial path to Sales Order.

---

## Phase 5 — Project planning and tasks

| Work | Detail |
|---|---|
| Project from SO automation | Idempotent link Opportunity/SO/Contract |
| Lifecycle Workflow | Planning → Active → Completed → Closed (+ Hold/Cancel reasons) |
| Task gates | Checklist / acceptance before Completed |
| Dependencies | Child table FS/SS/FF/SF + cycle detection |
| Templates | Project Template packs for IT / Networking / CCTV / Solar EPC (optional flags) |
| Islands | Extend `project_overview` for milestones/blockers |

**Reuse:** Project, Task, Project Template/Type.  
**Tests:** Hierarchy, invalid dependency rejected, milestone tracker.  
**Exit:** Executable WBS on native Project/Task.

---

## Phase 6 — Resource allocation and timesheets

| Work | Detail |
|---|---|
| Resource Allocation DocType | Employee, project, %, dates, skills filter |
| Conflict / over-allocation checks | vs Leave Application |
| Timesheet Workflow | Submit → Approve/Reject |
| Utilization reports | Extend native + custom script report |
| Desk views | Workload matrix page/report |

**Reuse:** Employee, Timesheet, Activity Type/Cost.  
**Tests:** Over-allocation blocked; approved timesheet only billable path.  
**Exit:** Capacity-aware staffing + approved time.

---

## Phase 7 — Budget, procurement, financial integration

| Work | Detail |
|---|---|
| Budget mapping | Project ↔ Cost Center / Accounting Dimension / Budget |
| Variance alerts | Scheduler vs GL + expense + timesheet cost |
| Procurement | Enforce `project` on MR/PO where required |
| Billing helpers | Milestone / T&M invoice creation from approved sources |
| Costing island | Harden `project_costing` against empty currency/edge cases |

**Reuse:** Budget, SI, PE, MR, PO, Stock.  
**Tests:** No invented amounts; invoice ties to SO/Project; no double GL.  
**Exit:** Project P&L from accounting truth.

---

## Phase 8 — Delivery and customer portal

| Work | Detail |
|---|---|
| Deliverables / acceptance | DocTypes or Task subtype + customer sign-off |
| Industry checklists | Configurable by Project Type |
| Portal | Customer sees own projects, milestones, approved files, quotations, invoices, issues |
| Hardening | Hide cost, margins, internal notes, other customers |

**Tests:** Portal user URL/API cannot read foreign project or cost fields.  
**Exit:** Secure customer collaboration surface.

---

## Phase 9 — Risk, change, support, SLA

| Work | Detail |
|---|---|
| Project Risk | NEW DocType |
| Project Change Request | NEW + Workflow (cost/schedule impact) |
| Support | Extend Issue (priority, project link, SLA fields) |
| SLA jobs | Response/resolution breach notifications |
| Helpdesk decision gate | Only if Issue proves insufficient |

**Tests:** Change cannot implement without approval; SLA breach notifies.  
**Exit:** Governance pack live.

---

## Phase 10 — Dashboards, reports, automation

| Work | Detail |
|---|---|
| Persona workspaces | Owner, CRM, Project Director, PM, Employee, Finance |
| Script Reports | Campaign ROI, resource utilization, delivery performance, etc. |
| Notifications matrix | Full brief §25 set as configurable Notification records |
| Deduping | Hash/idempotent alert keys |

**Tests:** Each KPI SQL-backed; empty DB → zeros not mocks.  
**Exit:** BI layer accepted.

---

## Phase 11 — Security, permissions, multi-tenant readiness

| Work | Detail |
|---|---|
| Role Permission Matrix | `ROLE_PERMISSION_MATRIX.md` implemented + tested |
| API/URL bypass suite | pytest |
| Company isolation | Multi-company smoke |
| Tenant isolation | Provision second site via existing script; prove no cross-DB leak |
| Security audit doc | `SECURITY_AUDIT.md` CRM section |

**Exit:** Acceptance criteria 8–10 addressed.

---

## Phase 12 — Hostinger deployment preparation

| Work | Detail |
|---|---|
| Install path | Document `automystics_crm` mount like HRMS |
| Option 1 vs 2 | Update `HOSTINGER_DEPLOYMENT.md` CRM notes |
| Backup/restore drill | Include new app |
| Secrets | No credentials in git |

**Exit:** Reproducible deploy runbook.

---

## Phase 13 — E2E testing, optimization, production readiness

| Work | Detail |
|---|---|
| Lifecycle scripts | Lead-to-cash + project-to-close |
| Security + performance | 25/50/100 concurrent (honest results) |
| Regression | HRMS leave/payroll/ESS still green |
| Docs closeout | Test cases, known issues, progress 100% for scoped MVP |

**MVP vs full brief:** Phase 13 may ship an **MVP slice** (P0–P2) with P3 items tracked in `CRM_PROJECT_KNOWN_ISSUES.md` if time-boxed — never fake completion.

---

## Documentation set (map to brief §32)

| Doc | Phase introduced |
|---|---|
| CRM_PROJECT_ARCHITECTURE_AUDIT.md | 1 |
| EXISTING_MODULE_INVENTORY.md | 1 |
| CRM_PROJECT_GAP_ANALYSIS.md | 1 |
| CRM_PROJECT_IMPLEMENTATION_PLAN.md | 1 |
| CRM_PROJECT_PROGRESS.md | 1+ |
| CRM_PROJECT_ARCHITECTURE.md | 2 |
| CRM_REQUIREMENTS.md | 2 |
| CRM_FEATURE_TRACEABILITY.md | 2+ |
| CRM_WORKFLOW_MATRIX.md | 2–4 |
| CRM_DATABASE_DESIGN.md | 2 |
| CRM_API_DOCUMENTATION.md | 3+ |
| PROJECT_MANAGEMENT_GUIDE.md | 5–6 |
| SALES_PROCESS_GUIDE.md | 3–4 |
| CUSTOMER_PORTAL_GUIDE.md | 8 |
| ROLE_PERMISSION_MATRIX.md | 2/11 |
| APPROVAL_MATRIX.md | 2/4/11 |
| HOSTINGER_DEPLOYMENT.md | 12 (CRM addendum; may extend existing Hostinger doc) |
| SECURITY_AUDIT.md | 11 |
| PERFORMANCE_TEST_RESULTS.md | 13 |
| CRM_PROJECT_TEST_CASES.md | 3–13 |
| CRM_PROJECT_KNOWN_ISSUES.md | ongoing |

---

## Suggested first engineering PR after Phase 1

1. Create `automystics_crm` skeleton + install on `staging.erp360.local`.  
2. Lead Web Form + Assignment Rule + 3 Notifications.  
3. Quotation Approval workflow (draft).  
4. Progress + test notes.

No production schema changes until staging migrate + smoke pass.
