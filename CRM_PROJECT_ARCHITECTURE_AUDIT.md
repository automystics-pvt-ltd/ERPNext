# CRM + Project Management Architecture Audit

**Audit date:** 2026-12-03 (Asia/Calcutta)  
**Production site:** `https://erp360.automystics.tech`  
**Git repo:** `automystics-pvt-ltd/ERPNext` (sparse islands + `automystics_hrms` + Hostinger metadata)  
**Method:** Live Docker / MariaDB / bench inspection on Hostinger VPS `srv1609330` + in-repo inventory. No destructive changes. No core forks.

**Phase:** 1 — Existing ERPNext and Frappe audit (mandatory before CRM/PM build)

---

## 1. Stack versions (production)

| Component | Version / value | Notes |
|---|---|---|
| Frappe Framework | **16.62.0** | Bench image `frappe/erpnext:v16.61.0` lineage |
| ERPNext | **16.61.0** | Includes native CRM, Selling, Projects, Support, Accounts, Buying, Stock |
| Frappe HR (`hrms`) | **16.60.1** (`version-16`) | Bind-mounted from `/opt/erp360/persistent/apps/hrms` |
| `india_payroll` | **16.2.0** | Installed on site |
| `automystics_hrms` | **0.0.1** | Installed; HR-only custom layer |
| Optional `crm` (Frappe CRM) | **Not installed** | App dir absent — **do not install** (would duplicate Lead/Opportunity with CRM Lead/Deal) |
| Optional `helpdesk` | **Not installed** | App dir absent — evaluate later; use ERPNext `Issue` first |
| Python | 3.14.x (container) | |
| MariaDB | 11.8 (Docker) | utf8mb4 / InnoDB |
| Redis | cache + queue containers | |
| Sites on bench | `erp360.automystics.tech`, `staging.erp360.local` | `dns_multitenant: true` |

**DocTypes total:** 1046 · **Custom Fields:** 144 · **Enabled users:** 4 · **Server Scripts:** 0

---

## 2. Host infrastructure (as-is)

| Resource | Observed | Enterprise CRM brief target | Gap |
|---|---|---|---|
| vCPU | **4** | App 8 / DB 4 | Single-box Stage 1 only |
| RAM | **15 GiB** | App 32 / DB 16 | OK for initial CRM/PM; split later |
| Disk | **193 GB** NVMe (~70 GB used) | 400+200 | Headroom for now |
| Plan | Hostinger **KVM 4** | Split App+DB VPS | Documented in `HOSTINGER_VPS_DEPLOYMENT.md` |
| OS | Ubuntu 24.04 + CloudPanel | Ubuntu LTS | OK |

Topology (unchanged from backend audit): CloudPanel NGINX → Docker frontend → Gunicorn backend; MariaDB + Redis on compose network; Postfix for outbound mail.

---

## 3. Architectural stance (binding decisions)

| Decision | Rationale |
|---|---|
| **Reuse ERPNext CRM DocTypes** (`Lead`, `Opportunity`, `Campaign`, `Prospect`, `Customer`, `Contact`, `Address`) | All present and wired to Selling; zero transactional CRM data yet — safe to extend |
| **Reuse ERPNext Projects** (`Project`, `Task`, `Timesheet`, `Project Type`, `Project Template`, `Project Update`, `Activity Type`/`Cost`) | Native foundation; Vue islands already exist for overview + costing |
| **Reuse Selling / Accounts / Buying / Stock / Support** | Quotation → Sales Order → Invoice → Payment; Material Request / PO; Issue for support |
| **Do not create duplicate core DocTypes** | Lead, Customer, Opportunity, Quotation, SO, Project, Task, Timesheet, Employee, Supplier, PO, Sales Invoice already exist |
| **Do not install Frappe CRM (`crm`) app** | Introduces parallel `CRM Lead` / `CRM Deal` / `CRM Organization` (absent today) and splits the pipeline |
| **Do not fork Frappe/ERPNext core** | Custom work in a **new** app (recommended: `automystics_crm`) + optional Custom Fields/hooks |
| **Keep `automystics_hrms` HR-scoped** | No CRM/Project DocTypes or APIs in that app today; avoid mixing domains |
| **Tenant model** | Model B site-per-SaaS-customer + Model A multi-Company inside a site (`MULTI_TENANT_ARCHITECTURE.md`) |

---

## 4. Native CRM / Selling / Projects / Support capability map

### Present and usable (standard DocTypes = true on live site)

| Domain | DocTypes confirmed |
|---|---|
| CRM | Lead, Opportunity, Prospect, Campaign, Email Campaign, Appointment, Territory, Sales Person, Sales Partner |
| Party masters | Customer, Contact, Address, Customer Group, Supplier |
| Selling | Quotation, Sales Order, Delivery Note, Pricing Rule, Payment Terms Template, Item |
| Contracts | **Contract** |
| Projects | Project, Task, Timesheet, Project Type, Project Template, Project Update, Activity Type, Activity Cost |
| Support / after-sales | Issue, Warranty Claim, Maintenance Visit, Maintenance Schedule |
| Finance | Sales Invoice, Purchase Invoice, Payment Entry, Journal Entry, Budget, Cost Center, Accounting Dimension, Asset |
| Buying / Stock | Purchase Order, Material Request, BOM, Quality Inspection |
| Collaboration | Communication, ToDo, Event, Activity Log, Email Account |
| HR link | Employee, Department (HRMS) |

### Absent (intentionally)

| DocType / app | Status | Implication |
|---|---|---|
| CRM Lead / CRM Deal / CRM Organization | Missing | Frappe CRM not on site — keep it that way |
| HD Ticket | Missing | Helpdesk not installed |
| Newsletter | Missing as DocType name | Use Email Campaign / existing email tooling; do not rebuild a marketing ESP |

### Status option sets (native — extend via Property Setter / config, do not hardcode)

| DocType | Status options (live meta) |
|---|---|
| Lead | Lead, Open, Replied, Opportunity, Quotation, Lost Quotation, Interested, Converted, Do Not Contact |
| Opportunity | Open, Quotation, Converted, Lost, Replied, Closed |
| Project | Open, On Hold, Completed, Cancelled |
| Task | Open, Working, Pending Review, Overdue, Template, Completed, Cancelled |

**Gap note:** Desired enterprise stages (e.g. Assigned → Qualified; Planning → Delivered; Finish-to-Start dependency matrix; richer opportunity pipeline) exceed native options — add **configurable** stages via Custom Fields / child tables / workflows in the custom app, without replacing native status where Selling conversion depends on it.

---

## 5. Workspaces, dashboards, reports (live)

**Workspaces (35):** includes native **CRM**, **Selling**, **Projects**, **Support**, **Buying**, **Stock**, **Accounting**, **Invoicing**, **Payments**, plus full HR/Payroll/Automystics HR set.

**Dashboards (native charts):** CRM, Selling, Project, Accounts, Buying, Stock, HR/Payroll, etc. — figures will be empty until master/transaction data exists.

**Number cards:** New Lead, Open/Won Opportunity, Open Projects, Non Completed Tasks, Active Customers, Sales Order metrics, Issue metrics — all standard.

**Script reports relevant to CRM/PM (58 matching ref DocTypes):** including Lead Details, Lead Owner Efficiency, Campaign Efficiency, Sales Pipeline Analytics, Opportunity Summary by Sales Stage, Lost Opportunity, Project Summary, Delayed Tasks, Timesheet Billing Summary, Project Profitability (HR), Accounts Receivable, Gross Profit, Issue Analytics, etc.

**CRM/PM-specific Notifications:** **none** configured.  
**Web Forms:** published `issues` → Issue. No Lead web form yet.  
**Workflows:** **HR only** (Leave, Expense Claim, Attendance Correction). **Zero** Lead/Opportunity/Quotation/Project/Budget/Timesheet workflows.

---

## 6. Custom layer today

### `automystics_hrms` (installed)

- Custom DocTypes are **HR governance / ESS / payroll guards** only (Attendance Correction, Work Location, Login History, Exit Clearance, Policies, Approval Delegation, Retention, Integration Registry).
- Custom Fields on Project/Task/Timesheet are **HRMS expense/salary links**, not CRM fields.
- No Lead/Opportunity/Customer CRM APIs.

### Desk Vue islands (repo `islands/`)

| Island | Purpose |
|---|---|
| `project_overview` | Project health / progress / people / profitability cards |
| `project_costing` | Budget vs actual, billing, ledger, KPIs |

These are **UI overlays** on native Project data — preserve and extend; do not replace Project DocType.

### Property setters on CRM DocTypes

Mostly Quotation print/rounding + Customer naming series + **UTM analytics sections hidden** on Lead/Opportunity/Quotation. Revisit UTM visibility when campaign attribution is implemented.

---

## 7. Roles and permissions (CRM/PM relevant)

Native roles present include: Sales User/Manager/Master Manager, Projects User/Manager, Accounts User/Manager, Purchase User/Manager, Support Team, Customer (portal), Quality Manager, Maintenance Manager/User, System Manager, plus Automystics HR roles (Super Admin, Finance Manager, HR Admin/Executive, Payroll Admin, Employee Self Service).

**Missing vs enterprise brief (examples):** CRM Admin, Marketing Manager, Business Development Executive, Project Director, Delivery Manager, Resource Manager, Procurement Executive, Support Manager/Executive as first-class custom roles — seed in custom CRM app with Role Profiles; map to native DocPerm + User Permissions.

**Customer Portal:** Role `Customer` exists; Portal Settings `default_role` empty. Portal module present. No customer-facing project portal customization yet.

---

## 8. Data state (production)

| Entity | Count | Note |
|---|---|---|
| Company | 1 (`Automystics Pvt Ltd`, INR) | Habari/setup complete |
| Employee | 2 | HRMS live |
| Contact | 2 | No Customers yet |
| Lead / Opportunity / Customer / Quotation / SO / Project / Task / Timesheet / Issue / Campaign / Contract / PO / SI | **0** | Greenfield for CRM/PM transactions |
| Item / Supplier | 0 | Needed before quotations/procurement demos |

Safe to introduce Custom Fields, workflows, and seed masters without migrating historical CRM data.

---

## 9. Integrations and APIs

| Area | State |
|---|---|
| Website lead capture | No published Lead Web Form; API/webhooks not custom-built |
| Email | Outgoing via Postfix bridge (existing backend audit) |
| WhatsApp / LinkedIn / ads | Not installed |
| Payment gateways | `payments` app not installed |
| Helpdesk / telephony apps | Not installed (ERPNext Telephony module exists) |
| BI export | Standard reports + future REST; no separate warehouse |

---

## 10. Risks if Phase 2+ is done incorrectly

1. Installing Frappe CRM beside ERPNext CRM → dual pipelines and broken Lead→Quotation conversion.  
2. Duplicating Project/Task DocTypes → islands and Accounts project dimension break.  
3. Putting CRM DocTypes inside `automystics_hrms` → coupling HR migrate cycles to sales releases.  
4. Fabricating dashboard KPIs instead of querying DocTypes → fails acceptance criteria.  
5. Frontend-only stage restrictions without Workflow / `has_permission` / validate hooks → API bypass.  
6. Assuming Company field = SaaS tenant isolation → violates multi-tenant architecture.

---

## 11. Recommended application topology (post-audit)

```
frappe + erpnext + hrms + india_payroll + automystics_hrms   [existing]
+ automystics_crm (NEW custom app)                           [CRM/PM extensions only]
    ├── Custom Fields / Property Setters on standard DocTypes
    ├── New DocTypes ONLY for true gaps (Risk, Issue Log?, Change Request,
    │     Resource Allocation, Proposal pack, SLA Policy, portal helpers)
    ├── Workflows, Notifications, Assignment Rules
    ├── Whitelisted APIs + permission hooks
    ├── Workspaces / Number Cards extending native CRM & Projects
    └── Portal pages for Customer project view
```

Optional later (evaluate, do not default-install): Frappe Helpdesk, Payments app, external ESP — each must prove it does not duplicate core DocTypes.

---

## 12. Companion documents

| Document | Purpose |
|---|---|
| `EXISTING_MODULE_INVENTORY.md` | Detailed module/DocType/report/role inventory |
| `CRM_PROJECT_GAP_ANALYSIS.md` | Requirement vs native capability matrix |
| `CRM_PROJECT_IMPLEMENTATION_PLAN.md` | Phased build plan Phases 2–13 |
| `CRM_PROJECT_PROGRESS.md` | Phase completion tracker |
| Existing backend/HRMS docs | Deployment, tenancy, security baseline |

**Phase 1 verdict:** Native ERPNext already covers the core Lead-to-Cash and Project-to-Timesheet spine. The enterprise CRM/PM programme should **extend**, not replace, that spine via a dedicated custom app and controlled workflows.
