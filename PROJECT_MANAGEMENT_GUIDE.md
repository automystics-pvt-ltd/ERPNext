# Project Management Guide (erp360)

**Updated:** 2026-12-03 (Asia/Calcutta)  
**App:** `automystics_crm` (extends native ERPNext Projects — no fork)

## Is it deployed?

Yes on production (`erp360.automystics.tech`) when `automystics_crm` is installed. Confirm:

| Check | Expected |
|---|---|
| Apps | `automystics_crm` in installed apps |
| Workspace | **Project Management** at `/desk/project-management` |
| Apps screen | Tile **CRM & Project Management** (Frappe shows one tile per installed app; open it then use Dock **Project Management**, or open the deep link) |
| Custom DocTypes | Resource Allocation, Project Risk, Project Change Request, Project Deliverable |
| Workflows | Automystics Project Lifecycle; Timesheet / Resource Allocation / Project Change Approval |

Staging (`staging.erp360.local`) has the same app; Leave Application / full HRMS leave-conflict is production-only.

## Desk links (bookmark these)

| Surface | URL |
|---|---|
| Project Management workspace | https://erp360.automystics.tech/desk/project-management |
| Apps tile (CRM + PM) | https://erp360.automystics.tech/desk → **CRM & Project Management** |
| Automystics CRM (commercial) | https://erp360.automystics.tech/desk/automystics-crm |
| Native Projects workspace | https://erp360.automystics.tech/app/projects |
| Project list | https://erp360.automystics.tech/desk/project/view/list |
| Task list | https://erp360.automystics.tech/desk/task/view/list |
| Timesheet list | https://erp360.automystics.tech/desk/timesheet/view/list |
| Resource Allocation | https://erp360.automystics.tech/desk/resource-allocation/view/list |
| Project Risk | https://erp360.automystics.tech/desk/project-risk/view/list |
| Project Change Request | https://erp360.automystics.tech/desk/project-change-request/view/list |
| Project Deliverable | https://erp360.automystics.tech/desk/project-deliverable/view/list |

AwesomeBar: type **Project Management** → Open workspace.

## End-to-end delivery workflow

```
Sales Order (submitted)
    → Project auto-created (Planning)  [or Sales Order → Ensure Project]
        → Tasks / milestones (from Project Template optional)
        → Resource Allocation (≤100%, leave conflict if HRMS)
        → Timesheet (approval workflow)
        → Project Deliverable (Pending → In Review → Accepted / Rework)
        → Project Risk / Project Change Request (governance)
        → Issue / SLA (support)
        → Billing: create_project_invoice_draft API
```

### 1. Create Project from sales

1. Complete CRM path: Lead → Opportunity → Quotation → Sales Order (see `SALES_PROCESS_GUIDE.md`).
2. On **Sales Order submit**, a Project is created in **Planning** unless **Skip Auto Project** is set.
3. Optional: set **Project Template** (IT Services / Networking / CCTV / Solar EPC packs) before submit.
4. Or use Desk button **Ensure Project** on Sales Order (`automystics_crm.api.project.create_from_sales_order`).

### 2. Project lifecycle (Workflow)

**Workflow:** `Automystics Project Lifecycle` on **Project**

| Transition | Meaning |
|---|---|
| Planning → Active | Kickoff / delivery started |
| Active → On Hold | Paused |
| On Hold → Active | Resume |
| Active → Completed | Delivery done |
| Completed → Closed | Administrative close |
| * → Cancelled | Cancelled (docstatus stays 0; status synced) |

Overview tab shows Automystics headline: **Milestones · Blockers · Overdue · Open tasks** (`get_milestones_and_blockers`).

### 3. Tasks

- Native **Task** under the Project; milestones use `is_milestone`.
- Automystics validates dependency / gate rules in `overrides/task.py` (no separate Task Workflow).

### 4. Resource Allocation

**DocType:** Resource Allocation  
**Workflow:** `Automystics Resource Allocation Approval` — Draft → Pending Approval → Approved / Rejected  

Rules:

- Single row and overlapping total **cannot exceed 100%**.
- If **Leave Application** exists (HRMS) and an **Approved** leave overlaps the allocation window → **Leave Conflict** block.

### 5. Timesheets

**Workflow:** `Automystics Timesheet Approval` — Draft → Pending Approval → Approved / Rejected  

Link timesheets to Project / Task; billing summary via report **Timesheet Billing Summary**.

### 6. Deliverables (field-driven)

**DocType:** Project Deliverable  
Statuses: Pending → In Review → Accepted / Rework (not a Frappe Workflow document).  
Exposed on customer portal view (cost fields stripped).

### 7. Risk & change

| DocType | Workflow / control |
|---|---|
| Project Risk | Status field (Open / Mitigating / Closed) |
| Project Change Request | `Automystics Project Change Approval` — Draft → Pending → (Finance if cost &gt; 0) → Approved / Rejected |

### 8. Procurement & support

- Material Request / Purchase Order: project link enforced where Automystics overrides apply.
- Issue: SLA fields + jobs; visible on portal project view.

## Roles (typical)

| Role | PM use |
|---|---|
| Project Director / Delivery Manager / Projects Manager | Lifecycle, PCR approve, templates |
| Team Lead / Project Coordinator | Tasks, deliverables, updates |
| Resource Manager | Resource Allocation |
| Finance / Accounts Manager | PCR with cost, invoice drafts |
| CRM Admin / System Manager | Full setup |

## APIs

| Method | Purpose |
|---|---|
| `automystics_crm.api.project.create_from_sales_order` | Idempotent Project from SO |
| `automystics_crm.api.project.get_milestones_and_blockers` | Desk overview strip |
| `automystics_crm.api.portal.get_my_projects` | Customer portal list |
| `automystics_crm.api.portal.get_project_portal_view` | Cost-stripped project payload |
| `automystics_crm.api.billing.create_project_invoice_draft` | Draft Sales Invoice for project |

## Related docs

- `CRM_WORKFLOW_MATRIX.md` — full workflow catalog  
- `SALES_PROCESS_GUIDE.md` — commercial handoff into Project  
- `CRM_PROJECT_KNOWN_ISSUES.md` — KI-04 Vue card, KI-05 portal UX, KI-07 load test  
