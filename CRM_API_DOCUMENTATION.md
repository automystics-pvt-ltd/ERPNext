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

## Later phases

Lead intake API, portal project status, billing helpers — documented when added. Guest lead intake will use rate limits and will **not** create Opportunities/Orders directly.
