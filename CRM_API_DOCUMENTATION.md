# CRM API Documentation

**Date:** 2026-12-03 (Asia/Calcutta)  
**App:** `automystics_crm`  
**Convention:** `@frappe.whitelist()` · JSON body · type-annotated · no `allow_guest` unless explicitly reviewed

## Phase 2

| Method | Path (method) | Auth | Purpose |
|---|---|---|---|
| `automystics_crm.api.ops.get_ops_status` | `/api/method/automystics_crm.api.ops.get_ops_status` | Desk roles (CRM Admin, Sales/Projects Manager, Finance Manager, Business Owner, System Manager, Super Admin) | Counts of native CRM/PM DocTypes + optional app flags |

### Example response

```json
{
  "message": {
    "app": "automystics_crm",
    "version": "0.0.1",
    "site": "erp360.automystics.tech",
    "counts": {"Lead": 0, "Project": 0},
    "optional_apps": {"crm": false, "helpdesk": false, "automystics_hrms": true},
    "workspace": true
  }
}
```

## Phase 3 — Lead intake

| Method | Auth | Purpose |
|---|---|---|
| `automystics_crm.api.lead.create_website_lead` | Guest (rate-limited) | Create Lead from website; honeypot; no Opportunity |

### Parameters

`first_name`, `email_id` (required); `last_name`, `mobile_no`, `company_name`, `requirement`, `utm_source`, `utm_medium`, `utm_campaign`, `website`, `honeypot` (must be empty).

### Limits

10 successful/attempted submissions per client IP per hour (Redis/cache).

## Phase 5 — Projects

| Method | Auth | Purpose |
|---|---|---|
| `automystics_crm.api.project.create_from_sales_order` | Projects/Sales managers | Idempotent Project create/link from submitted SO |
| `automystics_crm.api.project.get_milestones_and_blockers` | Project read | Milestones, dependency blockers, overdue open tasks |

### `create_from_sales_order` parameters

`sales_order` (required); `project_template` (optional Link name).

## Phase 7 — Billing

| Method | Auth | Purpose |
|---|---|---|
| `automystics_crm.api.billing.create_project_invoice_draft` | Finance/Accounts | Draft SI from Project/SO; **amount required** (never invented) |

## Phase 8 — Portal

| Method | Auth | Purpose |
|---|---|---|
| `automystics_crm.api.portal.get_my_projects` | Portal user | Customer-scoped project list |
| `automystics_crm.api.portal.get_project_portal_view` | Portal user | Milestones/deliverables/issues/quotations — **no cost fields** |
