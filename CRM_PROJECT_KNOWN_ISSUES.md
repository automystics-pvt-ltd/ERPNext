# CRM / PM Known Issues

**Updated:** 2026-12-03 (Asia/Calcutta)

| ID | Severity | Issue | Mitigation |
|---|---|---|---|
| KI-01 | High | ~~`automystics_crm` ephemeral until compose bind mount~~ | **Resolved 2026-12-03 (Asia/Calcutta):** persistent path `/opt/erp360/persistent/apps/automystics_crm` bind-mounted on erp360 services; `ensure-hrms.sh` editable install; staging + prod migrate OK |
| KI-02 | Medium | ~~Staging lacks sales Items / Quotation→SO~~ | **Resolved 2026-12-03 (Asia/Calcutta):** Lead→Opp→Quotation(submit)→SO(submit)→`create_from_sales_order`→portal view smoke PASS on `staging.erp360.local` (seeded Fiscal Year 2026, Standard Selling, Opportunity Type, CRM-SMOKE-SVC) |
| KI-03 | Medium | ~~Leave conflict unverified without Project~~ | **Resolved 2026-12-03 (Asia/Calcutta):** prod `erp360.automystics.tech` leave-conflict smoke PASS (`HR-EMP-00002` + approved Leave Application blocks Resource Allocation); staging still has no Leave Application DocType (HRMS not installed there) |
| KI-04 | Low | Vue `project_overview` milestones card not rebuilt | Desk headline panel + `get_milestones_and_blockers` API; use **Project Management** workspace `/desk/project-management` |
| KI-08 | Info | ~~PM looked “not deployed” (buried under CRM only)~~ | **Resolved 2026-12-03 (Asia/Calcutta):** dedicated **Project Management** workspace + apps tile; see `PROJECT_MANAGEMENT_GUIDE.md` |
| KI-05 | Low | Website portal pages thin (API-first Phase 8) | Use portal APIs; full portal UX in later iteration |
| KI-06 | Info | Budget variance alert needs GL Entry.project dimension usage | No alert when no GL rows (never invents spend) |
| KI-07 | Info | Concurrent load 25/50/100 not load-tested in this agent run | Track for Phase 13 hardening on dedicated load window |
