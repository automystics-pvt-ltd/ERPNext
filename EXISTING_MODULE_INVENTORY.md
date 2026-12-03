# Existing Module Inventory — CRM / Projects / ERP Spine

**Date:** 2026-12-03 (Asia/Calcutta)  
**Source of truth:** Production `erp360.automystics.tech` via `bench --site … console` + repository `automystics_hrms/` + `islands/`.  
**Companion:** `CRM_PROJECT_ARCHITECTURE_AUDIT.md`

---

## A. Installed apps

| App | Version | CRM/PM role |
|---|---|---|
| frappe | 16.62.0 | Framework, Desk, Portal, Workflow, Notification, files, jobs |
| erpnext | 16.61.0 | CRM, Selling, Projects, Support, Accounts, Buying, Stock, Maintenance |
| hrms | 16.60.1 | Employee, leave, attendance, payroll, expenses (timesheet profitability reports) |
| india_payroll | 16.2.0 | India payroll compliance |
| automystics_hrms | 0.0.1 | Custom HR/ESS only |

**Not installed / not on disk:** `crm`, `helpdesk`, `payments`, `wiki`, `telephony` (app), `lending`.

**Bench `apps.txt`:** frappe, erpnext, hrms, india_payroll, automystics_hrms.

---

## B. ERPNext modules (live Module Def)

| App | Modules |
|---|---|
| erpnext | Accounts, Assets, Bulk Transaction, Buying, Communication, **CRM**, EDI, ERPNext Integrations, Maintenance, Manufacturing, **Portal**, **Projects**, Quality Management, Regional, **Selling**, Setup, Stock, Subcontracting, **Support**, Telephony, Utilities |
| hrms | Expenses, HR, HR Setup, Leaves, Payroll, Performance, Recruitment, Shift and Attendance, Tax and Benefits, Tenure |
| india_payroll | India Payroll |
| automystics_hrms | Automystics HRMS |

---

## C. DocType presence matrix (live)

### C1. Reuse — do not recreate

| DocType | Exists | Records | Notes |
|---|---|---|---|
| Lead | Yes | 0 | Native statuses; UTM section hidden via Property Setter |
| Opportunity | Yes | 0 | Pipeline reports exist |
| Prospect | Yes | 0 | |
| Campaign | Yes | 0 | |
| Email Campaign | Yes | 0 | Prefer over building ESP |
| Customer | Yes | 0 | Naming series property setters |
| Contact | Yes | 2 | |
| Address | Yes | — | |
| Quotation | Yes | 0 | Classic print format default |
| Sales Order | Yes | 0 | |
| Sales Invoice | Yes | 0 | |
| Delivery Note | Yes | 0 | |
| Payment Entry | Yes | 0 | |
| Contract | Yes | 0 | Use for agreements |
| Project | Yes | 0 | + HRMS `total_expense_claim` CF |
| Task | Yes | 0 | + HRMS expense CF |
| Timesheet | Yes | 0 | + `salary_slip` CF from HRMS |
| Project Type / Template / Update | Yes | — | |
| Activity Type / Activity Cost | Yes | — | |
| Issue | Yes | 0 | Web Form `issues` published |
| Warranty Claim | Yes | — | |
| Maintenance Visit / Schedule | Yes | — | |
| Supplier / Purchase Order / Material Request | Yes | 0 | |
| Employee / Department / Company | Yes | 2 / — / 1 | |
| Budget / Cost Center / Accounting Dimension | Yes | — | Project costing linkage |
| Item / BOM / Quality Inspection / Asset | Yes | Item=0 | |

### C2. Absent — do not introduce via Frappe CRM / Helpdesk unless re-evaluated

| DocType | Exists |
|---|---|
| CRM Lead | No |
| CRM Deal | No |
| CRM Organization | No |
| HD Ticket | No |
| Newsletter (name) | No |

---

## D. Workspaces (public)

Accounting, Financial Reports, Invoicing, Payments, Assets, Automation, **Automystics HR**, Build, Buying, **CRM**, Email, Expenses, Flow, HR Setup, India Payroll, Integrations, Leaves, Manufacturing, Payroll, Performance, Printing, **Projects**, Quality, Recruitment, **Selling**, ERPNext Settings, Home, Shift & Attendance, Stock, **Support**, System, Tax & Benefits, Tenure, Users, Website.

---

## E. Dashboards and number cards

**Dashboards:** Payments, Human Resource, Expense Claims, Attendance, Employee Lifecycle, Recruitment, Payroll, Stock, Buying, Selling, **Project**, **CRM**, Accounts, Asset, Manufacturing.

**Number cards (CRM/PM-relevant):** New Lead (Last 1 Month), Open Opportunity, New/Won Opportunity (Last 1 Month), Open Projects, Non Completed Tasks, Active Customers, Sales Orders Count/Amount/to Bill/to Deliver, Annual Sales, Open/Overdue/Resolved Issues.

---

## F. Reports (CRM / Projects / Selling / Support / AR sample)

| Module | Ref | Report |
|---|---|---|
| CRM | Lead | Lead Details, Lead Owner Efficiency, Campaign Efficiency, Prospects Engaged But Not Converted |
| CRM | Opportunity | Sales Pipeline Analytics, Opportunity Summary by Sales Stage, Lost Opportunity, First Response Time, Lead Conversion Time |
| Selling | Quotation / SO / Customer | Lost Quotations, Quotation Trends, Sales Order Analysis/Trends/Analytics, Territory/Sales Person targets, Customer Acquisition and Loyalty, Credit Balance, Inactive Customers |
| Projects | Project / Task / Timesheet | Project Summary, Project wise Stock Tracking, Delayed Tasks Summary, Daily Timesheet Summary, Timesheet Billing Summary |
| HR | Timesheet | Project Profitability, Employee Hours Utilization Based On Timesheet |
| Accounts | Sales Invoice / Payment | Accounts Receivable (+ Summary), Sales Register, Gross Profit, Customer Ledger Summary, … |
| Support | Issue | Issue Summary, Issue Analytics, First Response Time, Support Hour Distribution |

Full matching set: **58** reports (see live audit dump).

---

## G. Roles (filtered inventory)

Accounts Manager/User, Customer, Desk User, Employee, Employee Self Service, Finance Manager, HR Admin/Executive/Manager/User, Inbox User, Maintenance Manager/User, Manufacturing Manager/User, Newsletter Manager, Payroll Admin/Manager, **Projects Manager/User**, Purchase Manager/Master Manager/User, Quality Manager, **Sales Manager/Master Manager/User**, Stock Manager/User, Super Admin, Support Team, System Manager, Website Manager.

---

## H. Workflows

| Workflow | Document | Active |
|---|---|---|
| Leave Application Approval | Leave Application | Yes |
| Expense Claim Approval | Expense Claim | Yes |
| Attendance Correction Approval | Attendance Correction Request | Yes |

**CRM/PM workflows:** none.

---

## I. Notifications / Web Forms / Server Scripts

| Kind | CRM/PM state |
|---|---|
| Notification (Lead/Opp/Project/Task/Quotation/SO/Issue/Timesheet) | **None** |
| Web Form | `issues` (Issue, published) |
| Server Script | **0** |

---

## J. Custom Fields on CRM/PM DocTypes

| DocType | Custom fields |
|---|---|
| Project | `total_expense_claim` (Currency) — HRMS |
| Task | `total_expense_claim` (Currency) — HRMS |
| Timesheet | `salary_slip` (Link) — HRMS |
| Lead / Opportunity / Customer / Quotation / SO / Issue | **No** Automystics CRM custom fields |

---

## K. Custom DocTypes (`automystics_hrms`)

Company Policy, Policy Acknowledgement, Approval Delegation, Data Retention Policy, HR Integration Registry, Employee Login History, Authorised Work Location, Employee Location Consent, Attendance Correction Request, Exit Clearance Checklist, Exit Clearance Item (child).

**None are CRM/PM entities.**

---

## L. Frontend islands (repository)

| Path | Function |
|---|---|
| `islands/src/project_overview/` | Project overview Vue island |
| `islands/src/project_costing/` | Project costing / billing / ledger Vue island |

No Lead/Opportunity/Kanban CRM islands in repo.

---

## M. Portal

- Role **Customer** exists.  
- Portal Settings default role: empty.  
- ERPNext Portal module installed.  
- No custom customer project portal pages in `automystics_hrms` www routes (ESS/HR routes only).

---

## N. Deployment / sites

| Item | Value |
|---|---|
| Primary site | `erp360.automystics.tech` |
| Staging site | `staging.erp360.local` |
| Compose | `/opt/erp360/docker-compose.yml` project `erp360` |
| Docs | `HOSTINGER_VPS_DEPLOYMENT.md`, `MULTI_TENANT_ARCHITECTURE.md`, `BACKEND_*` |

---

## O. Inventory conclusion

ERPNext v16 on erp360 already ships a **complete native CRM + Selling + Projects + Support + Finance + Buying** DocType graph. Custom work should inventory-extend this list, not parallel it. Transactional tables are empty — ideal for schema extensions and workflow seeding.
