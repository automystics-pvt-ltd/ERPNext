# CRM + Project Management Gap Analysis

**Date:** 2026-12-03 (Asia/Calcutta)  
**Baseline:** Live erp360 (Frappe 16.62.0 / ERPNext 16.61.0 / HRMS 16.60.1 / india_payroll 16.2.0 / automystics_hrms 0.0.1)  
**Inputs:** Enterprise PM-CRM brief §§1–35 · `CRM_PROJECT_ARCHITECTURE_AUDIT.md` · `EXISTING_MODULE_INVENTORY.md`

Status key: `NATIVE` · `EXTEND` · `NEW` · `DEFER` · `AVOID`

---

## 1. Executive summary

| Finding | Verdict |
|---|---|
| Lead → Opportunity → Customer → Quotation → Sales Order → Project → Timesheet → Invoice spine | **NATIVE** — implement process, not DocTypes |
| Marketing campaign ROI / UTM / lead scoring / assignment rules | **EXTEND** |
| Configurable opportunity stages / Kanban with approvals | **EXTEND** (+ Workflow) |
| Proposal packs, SLA, WBS dependency types, resource capacity matrix | **NEW** (custom DocTypes / child tables) |
| Risk / Issue governance / Change Request | **NEW** (avoid colliding with Support `Issue` naming) |
| Customer project portal | **EXTEND** Portal |
| Frappe CRM / Helpdesk apps | **AVOID** by default |
| SaaS multi-tenant | **EXTEND** existing Model B docs — not Company-only |

---

## 2. Lead-to-Cash gaps

| ID | Requirement | Status | Native asset | Gap / action |
|---|---|---|---|---|
| G-L2C-01 | Lead registration + ID | NATIVE | Lead | Seed naming series / sources |
| G-L2C-02 | Lead sources (web, ads, referral, …) | EXTEND | Lead.source | Expand Source options; Web Form + API |
| G-L2C-03 | Assignment / ownership | EXTEND | Lead Owner, Assignment Rule | Configure rules + notifications |
| G-L2C-04 | Duplicate detection | EXTEND | Partial native email checks | Strengthen validate in custom app |
| G-L2C-05 | Lead scoring / aging | NEW | — | Custom fields + scheduled job |
| G-L2C-06 | Configurable statuses | EXTEND | Lead.status | Property Setter + map to conversion rules carefully |
| G-L2C-07 | Qualification → Opportunity | NATIVE | Make Opportunity from Lead | Enforce via permissions/workflow |
| G-L2C-08 | Customer creation | NATIVE | Lead convert | |
| G-L2C-09 | Quotation / negotiation / approval | EXTEND | Quotation | Workflow + discount approval |
| G-L2C-10 | Sales Order / Contract | NATIVE | SO + Contract | Link Contract to SO/Project |
| G-L2C-11 | Project from SO | NATIVE | Project from SO | Automate + prevent duplicate projects |
| G-L2C-12 | Invoice + payment | NATIVE | SI + Payment Entry | Milestone billing helpers |
| G-L2C-13 | Bypass prevention | NEW | — | Workflow + `validate` + no guest whitelists |

---

## 3. Marketing / campaign gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-MKT-01 | Campaign master | NATIVE | Use Campaign |
| G-MKT-02 | Budget / channel / ROI dashboard | EXTEND | Custom fields + script report |
| G-MKT-03 | UTM tracking | EXTEND | Unhide UTM sections (currently Property Setter hidden) |
| G-MKT-04 | Email marketing engine | AVOID/DEFER | Use Email Campaign; external ESP via Integration Registry pattern |
| G-MKT-05 | Landing pages | EXTEND | Web Form / Website |

---

## 4. CRM / Customer 360 gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-CRM-01 | Customer / Contact / Address | NATIVE | |
| G-CRM-02 | 360 timeline | EXTEND | Workspace + links (Opp, SO, Project, Issue, Communication) |
| G-CRM-03 | Segmentation / health / NPS | NEW | Custom fields + periodic indicators |
| G-CRM-04 | Parent-child customers | EXTEND | Native is_group / represents_company patterns where applicable |
| G-CRM-05 | Data isolation | EXTEND | User Permissions + company + portal filters |

---

## 5. Pipeline / opportunity gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-PIP-01 | Opportunity DocType | NATIVE | |
| G-PIP-02 | 11-stage enterprise pipeline | EXTEND | Custom `sales_stage` options + Kanban; keep native status for conversion |
| G-PIP-03 | Probability / weighted forecast | EXTEND | Native probability + reports; enhance Sales Pipeline Analytics |
| G-PIP-04 | Competitors / decision makers | EXTEND | Child table Custom Fields |
| G-PIP-05 | Win/loss analysis | NATIVE | Lost Opportunity report + lost reason fields |
| G-PIP-06 | Prevent duplicate conversion | EXTEND | Server validate |

---

## 6. Proposals / contracts gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-PRP-01 | Quotation commercial | NATIVE | |
| G-PRP-02 | Technical proposal pack | NEW | DocType `Proposal` or Quotation attachments + template |
| G-PRP-03 | Contract / SLA / renewal | EXTEND | Contract + Custom Fields + expiry Notification |
| G-PRP-04 | PDF / email | NATIVE | Print Format + Email |

---

## 7. Project planning / WBS / tasks gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-PRJ-01 | Project / Task / hierarchy | NATIVE | parent_task |
| G-PRJ-02 | Lifecycle Draft→Closed | EXTEND | Expand status or custom `project_phase` + Workflow |
| G-PRJ-03 | Dependency types FS/SS/FF/SF | NEW | Child table + cycle detection (native deps limited) |
| G-PRJ-04 | Gantt / Kanban / calendar | EXTEND | Desk views + islands; enhance existing overview island |
| G-PRJ-05 | Milestones / acceptance | EXTEND | Task is_milestone + deliverable DocType/checklist |
| G-PRJ-06 | Industry packs (solar/CCTV/EPC) | NEW | Project Template + configurable checklists (feature flags by Project Type) |
| G-PRJ-07 | Completion gates | EXTEND | validate on Task status |

---

## 8. Resources / timesheets gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-RES-01 | Employee master | NATIVE | HRMS Employee |
| G-RES-02 | Skills / capacity / allocation % | NEW | Resource Allocation DocType + conflict checks |
| G-RES-03 | Leave-aware capacity | EXTEND | Read Leave Application / holidays |
| G-RES-04 | Timesheets billable | NATIVE | Timesheet |
| G-RES-05 | Timesheet approval workflow | EXTEND | Workflow (none today) |
| G-RES-06 | Feed costing without duplicates | EXTEND | Use native billing from timesheet; guard double posting |

---

## 9. Budget / procurement / finance gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-FIN-01 | Project budget | EXTEND | Project + Budget + Cost Center / dimension |
| G-FIN-02 | Cost categories / EAC / ETC | EXTEND | Islands + script reports; no invented numbers |
| G-FIN-03 | Over-budget approval | NEW | Workflow on budget breach events |
| G-FIN-04 | Project procurement | NATIVE | Material Request / PO with project field |
| G-FIN-05 | Milestone / T&M billing | EXTEND | Helpers around Sales Invoice from SO/Project/Timesheet |
| G-FIN-06 | Duplicate ledgers | AVOID | Never create parallel accounting |

---

## 10. Governance / support / portal gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-GOV-01 | Risk register | NEW | `Project Risk` DocType |
| G-GOV-02 | Issue management | NEW | `Project Issue` (name distinct from Support Issue) **or** carefully typed Issue |
| G-GOV-03 | Change requests | NEW | `Project Change Request` + approval |
| G-GOV-04 | Support tickets / SLA | EXTEND | Issue + SLA fields; Helpdesk = DEFER |
| G-GOV-05 | Customer portal | EXTEND | Portal pages; strip cost/internal fields |
| G-GOV-06 | Satisfaction / feedback | NEW | Simple feedback DocType linked to Project/Issue |

---

## 11. RBAC / workflow / automation gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-SEC-01 | Enterprise role catalog | EXTEND | Seed roles/profiles in `automystics_crm` |
| G-SEC-02 | Approval chains | EXTEND | Frappe Workflow on Quotation, SO, Project, Budget, Timesheet, Change Request |
| G-SEC-03 | Delegation | EXTEND | Reuse Approvals Delegation patterns from HRMS where possible |
| G-SEC-04 | Notifications | NEW config | Notification docs + scheduler (none CRM today) |
| G-SEC-05 | API bypass tests | NEW | Explicit permission tests in custom app |

---

## 12. BI / performance / deploy gaps

| ID | Requirement | Status | Action |
|---|---|---|---|
| G-BI-01 | Role dashboards | EXTEND | Workspace + Number Card + Script Reports on real data |
| G-BI-02 | Fabricated KPIs | AVOID | Forbidden |
| G-PERF-01 | Indexes / pagination | EXTEND | After data volume; slow query log already on |
| G-DEP-01 | Hostinger Option 1 | NATIVE ops | Documented; Option 2 split DB later |
| G-MT-01 | SaaS readiness | EXTEND | Site-per-tenant scripts already started |

---

## 13. Priority backlog (build order input)

**P0 — Foundation (Phases 2–4)**  
Custom app scaffold · Lead Web Form/API · Assignment + Notifications · Opportunity stage config · Quotation approval workflow · Customer 360 workspace links · Unhide/configure UTM  

**P1 — Projects core (Phases 5–6)**  
Project lifecycle workflow · Task gates · Resource Allocation · Timesheet workflow · Island enhancements  

**P2 — Money & delivery (Phases 7–8)**  
Budget alerts · Procurement project enforcement · Billing helpers · Portal · Deliverable/acceptance  

**P3 — Governance & BI (Phases 9–10)**  
Risk / Change Request · Support SLA · Role dashboards · Reports pack  

**P4 — Hardening (Phases 11–13)**  
RBAC tests · Multi-company/tenant drills · Hostinger Option 2 prep · E2E + performance  

---

## 14. Explicit non-goals (Phase 1 lock)

1. Do not install Frappe CRM app.  
2. Do not duplicate Lead/Customer/Opportunity/Quotation/SO/Project/Task/Timesheet/Employee/Supplier/PO/SI DocTypes.  
3. Do not modify Frappe or ERPNext core sources.  
4. Do not put CRM DocTypes into `automystics_hrms`.  
5. Do not mark dashboards complete with static numbers.  
6. Do not claim Helpdesk/WhatsApp/LinkedIn complete without authorized integrations.
