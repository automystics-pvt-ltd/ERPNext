# Role Permission Matrix (CRM / PM)

**Date:** 2026-12-03 (Asia/Calcutta)  
**Status:** Phase 11 — DocType JSON permissions ship with Resource Allocation / Risk / PCR / Deliverable; native DocPerm remain authoritative for ERPNext DocTypes. Portal isolation via `api.portal` + Customer User Permissions.

Access key: `F` full · `RW` read/write · `R` read · `S` submit/approve · `-` none · `P` portal only

| Persona (Role Profile) | Lead | Opp | Cust | Quot | SO | Project | Task | TS | Issue | SI/PE | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| System Manager / Super Admin | F | F | F | F | F | F | F | F | F | F | Break-glass |
| Business Owner | R | R | R | R | R | R | R | R | R | R | Dashboards |
| CRM Admin | F | F | F | F | RW | R | R | R | R | R | Config + CRM |
| Sales Manager | F | F | RW | S | S | R | R | R | R | R | Approvals |
| Sales Executive (Sales User + BDE) | RW | RW | RW | RW | RW | R | R | - | R | R | Own docs via user perms |
| Marketing Manager | RW | R | R | R | - | - | - | - | - | - | Campaign focus |
| Project Director | R | R | R | R | R | F | R | R | R | R | Portfolio |
| Projects Manager | R | R | R | R | R | F | F | S | RW | R | Delivery |
| Delivery Manager | R | R | R | R | R | RW | F | R | RW | - | Acceptance |
| Resource Manager | - | - | - | - | - | R | R | R | - | - | Allocations + Employee R |
| Team Lead / Coordinator | - | - | R | - | - | R | RW | RW | RW | - | Execution |
| Employee / Projects User | - | - | - | - | - | R* | RW* | RW* | RW* | - | Assigned only (*) |
| Finance Manager / Accounts | R | R | R | R | R | R | R | R | R | F | Billing |
| Procurement Manager/Exec | - | - | R | - | R | R | - | - | - | - | MR/PO |
| Support Manager/Exec | R | - | R | - | - | R | R | - | F | - | SLA |
| Customer (Portal) | - | - | P | P | P | P | P† | - | P | P | †milestones only; no cost |

### Implementation notes

1. Prefer **User Permissions** (Customer, Territory, Project) over broad role grants.  
2. Field-level: hide cost/margin from portal + non-finance roles via Property Setter / `permlevel`.  
3. Phase 11 adds automated permission bypass tests.  
4. Custom roles created by `automystics_crm.install.ensure_roles`; native Sales/Projects roles still required on profiles.
