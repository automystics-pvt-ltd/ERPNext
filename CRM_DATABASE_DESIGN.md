# CRM Database Design

**Date:** 2026-12-03 (Asia/Calcutta)  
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

## 2. Planned Custom Fields (Phases 3–7; not yet migrated)

| DocType | Field ideas | Purpose |
|---|---|---|
| Lead | `custom_lead_score`, `custom_next_follow_up`, `custom_qualification_notes` | Scoring / follow-up |
| Opportunity | `custom_pipeline_stage` (if native sales_stage insufficient), competitor child table | Enterprise pipeline |
| Project | `custom_opportunity`, `custom_contract`, `custom_billing_method`, `custom_delivery_manager` | Traceability |
| Task | `custom_acceptance_criteria`, `custom_completion_checklist` | Gates |
| Issue | `custom_sla_response_by`, `custom_sla_resolve_by` | SLA |
| Contract | `custom_sla_summary`, `custom_renewal_reminder_days` | Renewals |

Exact fieldnames finalized per phase with Property Setter review (UTM currently hidden).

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
