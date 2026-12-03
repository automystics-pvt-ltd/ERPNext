# Security Audit — Automystics CRM / PM

**Date:** 2026-12-03 (Asia/Calcutta)  
**Scope:** `automystics_crm` Phases 1–13 MVP

## Controls

| Area | Control |
|---|---|
| Core forks | None — Custom Fields / Workflows / hooks / new DocTypes only |
| Guest API | `create_website_lead` honeypot + IP rate limit |
| Portal | `get_project_portal_view` strips cost/budget/margins; customer scoped via Contact links + User Permission |
| Billing | `create_project_invoice_draft` requires finance roles; amount caller-supplied (never invented) |
| Approvals | Quotation/Contract/Timesheet/Allocation/PCR via Frappe Workflow (server-side) |
| Company | All commercial docs company-aware; tenant = site (Model B) |

## Residual risks

1. ~~Staging/production app mount for `automystics_crm`~~ — applied on erp360 VPS (KI-01 closed 2026-12-03 Asia/Calcutta).  
2. Portal role **Customer** DocPerm on Project Deliverable is read-only; full website portal pages are thin (API-first).  
3. Multi-company smoke needs second Company + masters (not fully exercised on staging).  
4. Field-level permlevel for margin fields on Quotation not customized — rely on role matrix + portal API omission.

## Verification performed

- Unit tests for lead/pipeline/task/allocation logic  
- Staging migrate + smoke for Phases 3–5; Phase 6+ DocType sync via migrate  
- Portal API denies cross-customer when User Permission / Contact links empty for Guest
