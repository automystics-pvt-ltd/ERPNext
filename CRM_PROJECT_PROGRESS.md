# CRM + Project Management Progress

**Updated:** 2026-12-03 (Asia/Calcutta)  
**Branch:** `cursor/crm-project-architecture-6d7e`

| Phase | Name | Status | Notes |
|---|---|---|---|
| 1 | Existing ERPNext / Frappe audit | **Complete** | Live bench inventory; four audit docs |
| 2 | Architecture design / `automystics_crm` scaffold | **Complete** | App + design docs; staging install |
| 3 | Lead generation and CRM | **Complete** | CF, duplicates, web form, API, assignment, notifications, aging |
| 4 | Sales pipeline, quotations, contracts | Not started | |
| 5 | Project planning and tasks | Not started | |
| 6 | Resource allocation and timesheets | Not started | |
| 7 | Budget, procurement, finance | Not started | |
| 8 | Delivery and customer portal | Not started | |
| 9 | Risk, change, support, SLA | Not started | |
| 10 | Dashboards, reports, automation | Not started | |
| 11 | Security, permissions, multi-tenant | Not started | |
| 12 | Hostinger deployment prep | Not started | |
| 13 | E2E testing and production readiness | Not started | |

## Phase 3 completion record

**Completed functionality:**

- Lead Custom Fields (score, priority, follow-up, value, age, requirement, allow duplicate)
- Duplicate email/mobile validation on Lead
- Website Web Form `website-enquiry` → `/lead-enquiry`
- Guest API `automystics_crm.api.lead.create_website_lead` (honeypot + rate limit)
- Assignment Rule round-robin; Notifications (new / owner / follow-up)
- Daily aging/score job + follow-up ToDos
- UTM section unhide + Website Enquiry UTM Source
- Customer 360 links on Automystics CRM workspace

**DocTypes created:** none (Custom Fields / Web Form / Notification / Assignment Rule only)

**API:** `create_website_lead` (guest)

**Tests:** local unittest scaffold + lead_utils; staging migrate + create lead + duplicate block

**Outstanding:** Persist compose mount before production; Phase 4 quotation workflow
