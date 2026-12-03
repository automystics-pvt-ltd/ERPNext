# Automystics CRM

Custom Frappe app that **extends** native ERPNext CRM, Selling, Projects, Support and Accounts for Automystics project-oriented businesses.

It does **not** fork Frappe/ERPNext, does **not** install Frappe CRM (`crm`), and does **not** duplicate Lead, Opportunity, Customer, Quotation, Sales Order, Project, Task, Timesheet, Employee, Supplier, Purchase Order or Sales Invoice.

## Stack

| App | Role |
|---|---|
| `frappe` 16+ | Framework, Workflow, Portal, Notifications |
| `erpnext` 16+ | CRM, Selling, Projects, Support, Accounts, Buying |
| `hrms` 16+ | Employee (resource allocation) |
| `automystics_crm` | Roles, workspace, future Custom Fields / governance DocTypes / APIs |

Companion HR app: `automystics_hrms` (separate domain; do not merge).

## Install

```bash
ln -sfn /path/to/ERPNext/automystics_crm /path/to/bench/apps/automystics_crm
bench get-app /path/to/ERPNext/automystics_crm --skip-assets
bench --site <site> install-app automystics_crm
```

On Hostinger erp360 Docker, mount under `/opt/erp360/persistent/apps/automystics_crm` following the HRMS pattern, then `bench install-app` on staging first.

## Phase status

See repository root `CRM_PROJECT_PROGRESS.md`. Phase 2 delivers scaffold + design docs; Lead/Opportunity workflows land in later phases.

## Desk

After migrate: **Automystics CRM** workspace (`/desk` / Awesomebar) with shortcuts to native Lead, Opportunity, Customer, Quotation, Project, Task, Timesheet, Issue, Campaign, Contract.
