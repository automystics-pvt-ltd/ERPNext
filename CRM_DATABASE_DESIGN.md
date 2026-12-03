# CRM Database Design

**Updated:** 2026-12-03 (Asia/Calcutta) — Phase 4 fields  
**Rule:** Prefer native tables. Add Custom Fields or new DocTypes only for gaps in `CRM_PROJECT_GAP_ANALYSIS.md`.

---

## 1. Native entities (reuse)

| Logical entity | DocType / table | Key links |
|---|---|---|
| Lead | `tabLead` | campaign_name, status, lead_owner |
| Opportunity | `tabOpportunity` | party_name, opportunity_from, sales_stage, status |
| Customer | `tabCustomer` | customer_group, territory, account_manager |
| Contact / Address | `tabContact`, `tabAddress` + Dynamic Link | |
| Quotation / SO / SI | Selling/Accounts tables | party, project (where applicable) |
| Contract | `tabContract` | party_name, start/end |
| Project / Task / Timesheet | Projects module | customer, sales_order, parent_task |
| Issue | `tabIssue` | customer, project (when set) |
| Campaign | `tabCampaign` | |
| Employee | `tabEmployee` | for allocation / timesheet |
| Budget / GL | Accounts | cost_center / project dimension |

Company field / permissions provide multi-company isolation **within** a site. SaaS tenants use **separate sites/DBs**.

---

## 2. Custom Fields

### Live (Phases 3–4)

| DocType | Fields | Purpose |
|---|---|---|
| Lead | `custom_lead_score`, `custom_priority`, `custom_next_follow_up`, `custom_estimated_value`, `custom_expected_purchase_date`, `custom_lead_age_days`, `custom_requirement`, `custom_qualification_notes`, `custom_allow_duplicate`, `custom_alternate_phone` | Scoring / follow-up / duplicates |
| Opportunity | `custom_decision_makers`, `custom_next_action`, `custom_next_action_date`, `custom_estimated_cost`, `custom_win_strategy`, `custom_expected_project_start` | Pipeline; native `competitors` reused |
| Contract | `custom_sla_terms`, `custom_renewal_date`, `custom_auto_renew`, `custom_notice_period_days`, `custom_linked_opportunity`, `custom_linked_sales_order` | SLA / renewal |
| Project | `custom_opportunity`, `custom_contract`, `custom_hold_reason`, `custom_cancel_reason`, `custom_closed_on`, `custom_billing_method`, `custom_delivery_manager` | Conversion + lifecycle |
| Task | `custom_acceptance_criteria`, `custom_completion_checklist`, `custom_acceptance_required`, `custom_acceptance_done` | Completion gates |
| Task Depends On | `custom_dependency_type` (FS/SS/FF/SF) | Dependency semantics |
| Sales Order | `custom_project_template`, `custom_skip_auto_project` | Auto Project on submit |

### Planned later (Phases 5–9)

| DocType | Field ideas | Purpose |
|---|---|---|
| Project | `custom_billing_method`, `custom_delivery_manager` | Delivery |
| Task | `custom_acceptance_criteria`, `custom_completion_checklist` | Gates |
| Issue | `custom_sla_response_by`, `custom_sla_resolve_by` | SLA |

Sales Stage masters seeded (not Custom Fields): Discovery → Closed Won/Lost.

---

## 3. Planned new DocTypes (Phases 6–9)

| DocType | Module | Notes |
|---|---|---|
| Resource Allocation | Automystics CRM | Employee, Project, %, from/to; conflict checks |
| Task Dependency | Automystics CRM (child) | FS/SS/FF/SF + cycle detection |
| Project Risk | Automystics CRM | Distinct from Support Issue |
| Project Change Request | Automystics CRM | Submittable + Workflow |
| Project Deliverable | Automystics CRM | Optional; may start as Task flags |

**Naming:** Never create DocType named `Issue` or `Lead`. Prefer `Project Issue` only if Support Issue cannot carry project governance.

---

## 4. Indexes / performance

- Rely on ERPNext indexes initially.  
- After volume: index Custom Field filter columns used in list views/reports.  
- Large reports: Script Report + pagination; avoid N+1 in whitelisted APIs.  
- Attachments stay in site files; no unbounded base64 in DB.

## 5. Migrations

- Empty `patches.txt` until first schema patch.  
- Custom Fields via `create_custom_fields` in install/migrate (idempotent).  
- No destructive drops of native columns.  
- Staging migrate before production.
