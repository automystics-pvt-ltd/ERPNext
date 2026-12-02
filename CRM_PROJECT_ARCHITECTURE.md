# CRM + Project Management Architecture

**Date:** 2026-12-03 (Asia/Calcutta)  
**Status:** Phase 2 design (scaffold landed in `automystics_crm`)  
**Depends on:** `CRM_PROJECT_ARCHITECTURE_AUDIT.md`

---

## 1. Goal

Deliver enterprise Lead-to-Cash and Project-to-Profit on erp360 by **extending** native ERPNext/Frappe, not replacing them.

## 2. Application layers

```
┌─────────────────────────────────────────────────────────────┐
│ Desk / Portal / Vue islands (project_overview, costing)     │
├─────────────────────────────────────────────────────────────┤
│ automystics_crm   │ roles, workspace, workflows*, CFs*, APIs│
│ automystics_hrms  │ HR/ESS only (unchanged domain)          │
├─────────────────────────────────────────────────────────────┤
│ erpnext (CRM, Selling, Projects, Support, Accounts, Buying) │
│ hrms + india_payroll                                        │
├─────────────────────────────────────────────────────────────┤
│ frappe (auth, Workflow, Notification, Portal, jobs, files)  │
├─────────────────────────────────────────────────────────────┤
│ MariaDB · Redis cache · Redis queue · NGINX · Gunicorn      │
└─────────────────────────────────────────────────────────────┘
* workflows / Custom Fields / governance DocTypes phased in 3–9
```

## 3. Canonical document spine (do not duplicate)

```
Lead → Opportunity → Customer (+ Contact/Address)
                 → Quotation → Sales Order ↔ Contract
                                    ↓
                                 Project → Task → Timesheet
                                    ↓
                    Material Request / PO (optional)
                                    ↓
                    Sales Invoice ← Payment Entry
                                    ↓
                                 Issue (support)
```

## 4. Custom app responsibilities (`automystics_crm`)

| Area | Approach |
|---|---|
| Roles / Role Profiles | Seeded on install/migrate |
| Desk discoverability | Automystics CRM workspace → native DocTypes |
| Lead scoring, UTM, assignment | Custom Fields + Assignment Rule + Notification |
| Opportunity stages | Configurable options + Kanban; keep native status for conversion |
| Approvals | Frappe Workflow on Quotation, Project, Timesheet, Change Request |
| True gaps | New DocTypes: Project Risk, Project Change Request, Resource Allocation, … |
| Portal | Website/Portal pages filtered by Customer |
| Ops API | `automystics_crm.api.ops.get_ops_status` |

## 5. Explicit exclusions

- Frappe CRM app (`CRM Lead` / `CRM Deal`)
- Helpdesk by default (revisit after Issue+SLA)
- Core source edits under `apps/frappe` / `apps/erpnext`
- Parallel GL / payment engines
- CRM entities inside `automystics_hrms`

## 6. Multi-company / SaaS

| Scope | Mechanism |
|---|---|
| Related legal entities | ERPNext `Company` + permissions |
| Independent SaaS customers | Model B: site-per-tenant (`MULTI_TENANT_ARCHITECTURE.md`) |
| Control plane | Outside tenant DBs |

## 7. Security invariants

1. Desk UI restrictions mirrored by DocPerm + `validate` / workflow.  
2. Whitelisted methods: authenticated, typed, role-checked.  
3. Portal never exposes cost, margin, or other customers.  
4. No guest APIs that create Opportunities/Orders without controls.

## 8. Deployment

Same Hostinger Docker bench as HRMS. Mount `automystics_crm` under persistent apps; install on **staging** before production. See Phase 12 / `HOSTINGER_VPS_DEPLOYMENT.md`.
