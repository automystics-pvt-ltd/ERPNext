# Approval Matrix (CRM / Projects)

**Date:** 2026-12-03 (Asia/Calcutta)  
**Implementation:** Frappe Workflow + Role. API/submit paths must refuse unauthorized transitions.

| Document | Trigger | L1 | L2 | Escalate | Reject |
|---|---|---|---|---|---|
| Lead reassignment (cross-team) | Owner change | Sales Manager | CRM Admin | — | N/A |
| Opportunity > threshold / discount | Value or stage | Sales Manager | Business Owner | — | Lost reason |
| Quotation | Submit / discount % | Sales Manager (discount &lt; 10%) | Finance Manager / Accounts Manager (discount ≥ 10%) via Workflow `Automystics Quotation Approval` | Business Owner | Rejected |
| Contract | Activate | Sales Manager via Workflow `Automystics Contract Approval` | Finance Manager / Accounts Manager | Business Owner | Rejected |
| Project create from SO | Create/activate | Projects Manager | Project Director | — | Cancel |
| Project budget / overspend | Breach alert | Projects Manager | Finance Manager | Business Owner | Rejected |
| Resource Allocation > capacity | Save | Resource Manager | Project Director | — | Rejected |
| Material Request / PO (project) | Submit | Purchase Manager | Projects Manager (project PO) | Finance Manager | Rejected |
| Timesheet | Submit | Reporting Manager / Projects User lead | Projects Manager | — | Rejected |
| Project Change Request | Submit | Projects Manager | Customer confirm (portal) + Finance if cost↑ | Project Director | Rejected |
| Deliverable / closure | Complete | Delivery Manager | Customer acceptance | Project Director | Rework |
| Project Close | Close | Project Director | Finance Manager (AR clear) | Business Owner | — |

Delegation: reuse patterns from `Approval Delegation` (HRMS) where applicable; CRM-specific delegation may be added later without bypassing Workflow.
