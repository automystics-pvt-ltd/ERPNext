# CRM Feature Traceability

**Updated:** 2026-12-03 (Asia/Calcutta)

| REQ | Feature | Phase | Status | Evidence |
|---|---|---|---|---|
| — | Live architecture audit | 1 | Done | `CRM_PROJECT_ARCHITECTURE_AUDIT.md` |
| — | Module inventory / gaps / plan | 1 | Done | inventory + gap + plan docs |
| REQ-S01 | Custom CRM/PM roles + Role Profiles | 2 | Scaffolded | `automystics_crm/install.py` |
| — | Automystics CRM workspace (native links) | 2 | Scaffolded | `setup/workspace.py` |
| — | Ops health API | 2 | Scaffolded | `api/ops.get_ops_status` |
| — | Architecture / requirements / DB / workflow docs | 2 | Done | this doc set |
| REQ-L01–L04 | Lead capture → convert | 3 | Done (intake) | Web Form `/lead-enquiry`, API `create_website_lead`, duplicate validate, assignment + notifications |
| REQ-L05 | Lead scoring / aging | 3 | Done | Custom fields + daily job |
| REQ-M01 | Campaign / UTM | 3–4 | Partial | UTM section unhidden; Website Enquiry UTM Source |
| REQ-C01 | Customer 360 workspace links | 3 | Done | Automystics CRM workspace card |
| REQ-P01 / REQ-Q01 | Pipeline + Quotation workflow | 4 | Done | Sales Stages; Opp CF; Quotation/Contract WF; expiry notify; conversion guards |
| REQ-J01–J02 | Project lifecycle + Task gates/deps/templates | 5 | Done | SO→Project; lifecycle WF; FS deps + cycles; industry templates; milestones API |
| REQ-R02 | Timesheet WF | 6 | Done | Automystics Timesheet Approval + billable flag |
| REQ-R01 | Resource Allocation | 6 | Done | DocType + capacity/leave guards + utilization report |
| REQ-F01–F03 | Budget / PO / billing | 7 | Done | Budget CF, variance job, MR/PO project enforce, invoice draft API |
| REQ-O01 | Customer portal | 8 | Done | Portal APIs + Project Deliverable (cost-stripped) |
| REQ-G01–G02 | Risk / Change / SLA | 9 | Done | Project Risk, PCR WF, Issue SLA fields/jobs |
| REQ-B01–B02 | Dashboards | 10 | Done | Script reports + workspace + notifications |
| REQ-S02 / REQ-T01 | Security + tenancy | 11 | Done | SECURITY_AUDIT_CRM.md + portal isolation |
| REQ-D01 | Hostinger CRM mount | 12 | Done | deploy compose + HOSTINGER runbook |
| — | E2E acceptance | 13 | Done (MVP) | Staging smokes; gaps in KNOWN_ISSUES |
