# CRM + Project Requirements (Traceable)

**Date:** 2026-12-03 (Asia/Calcutta)  
**Source brief:** Enterprise Project Management CRM + ERP (§§1–35)  
**Implementation status:** See `CRM_FEATURE_TRACEABILITY.md` and `CRM_PROJECT_PROGRESS.md`

Priority: `P0` must for MVP · `P1` near-term · `P2` later · `P3` optional/integration

| ID | Requirement | Priority | Native foundation | Custom work |
|---|---|---|---|---|
| REQ-L01 | Lead capture (web, manual, API) | P0 | Lead, Web Form | Web Form + guarded API |
| REQ-L02 | Lead assignment / ownership | P0 | Lead Owner | Assignment Rule + Notification |
| REQ-L03 | Duplicate detection | P0 | Partial | Server validate |
| REQ-L04 | Qualification → Opportunity | P0 | Native convert | Workflow/permission gates |
| REQ-L05 | Lead scoring / aging | P1 | — | CF + scheduler |
| REQ-L06 | Configurable lead stages | P1 | Lead.status | Property Setter / map carefully |
| REQ-M01 | Campaign + attribution | P1 | Campaign, UTM fields | Unhide UTM; ROI report |
| REQ-M02 | Full ESP / LinkedIn scrape | P3 | Email Campaign | External only; no scrape |
| REQ-C01 | Customer 360 | P0 | Customer, Communication | Workspace links |
| REQ-C02 | Segmentation / health | P2 | Customer Group | CF + indicators |
| REQ-P01 | Opportunity pipeline Kanban | P0 | Opportunity | Stage options + perms |
| REQ-P02 | Win/loss / forecast | P1 | Native reports | Extend |
| REQ-Q01 | Quotation + approval | P0 | Quotation | Workflow + discount rules |
| REQ-Q02 | Contract / renewal | P1 | Contract | CF + expiry Notification |
| REQ-Q03 | Technical proposal pack | P1 | Attachments | Optional Proposal DocType |
| REQ-J01 | Project from SO | P0 | Project | Idempotent automation |
| REQ-J02 | WBS / tasks / milestones | P0 | Task | Gates + dependency child table |
| REQ-J03 | Dependency types FS/SS/FF/SF | P1 | Limited native | Custom + cycle check |
| REQ-J04 | Industry templates | P2 | Project Template | Packs by Project Type |
| REQ-R01 | Resource allocation | P1 | Employee | Resource Allocation DocType |
| REQ-R02 | Timesheet approval | P0 | Timesheet | Workflow |
| REQ-F01 | Budget vs actual | P0 | Budget, Project, GL | Alerts + islands |
| REQ-F02 | Project procurement | P1 | MR / PO | Enforce project field |
| REQ-F03 | Milestone / T&M billing | P1 | SI | Helpers; no parallel ledger |
| REQ-G01 | Risk / change request | P1 | — | New DocTypes + Workflow |
| REQ-G02 | Support + SLA | P1 | Issue | SLA fields + jobs |
| REQ-O01 | Customer portal | P1 | Portal / Customer role | Filtered pages |
| REQ-S01 | Enterprise roles | P0 | Native + custom roles | Seeded in `automystics_crm` |
| REQ-S02 | Approval matrix | P0 | Workflow | Per DocType configs |
| REQ-B01 | Role dashboards | P1 | Workspace / Number Card | Persona workspaces |
| REQ-B02 | Real KPI data only | P0 | — | Policy / tests |
| REQ-T01 | Multi-tenant readiness | P1 | dns_multitenant | Site provisioning |
| REQ-D01 | Hostinger deploy docs | P1 | Existing VPS docs | CRM mount notes |
