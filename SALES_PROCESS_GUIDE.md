# Sales Process Guide (erp360 / Automystics CRM)

**Updated:** 2026-12-03 (Asia/Calcutta)

## Lead intake

1. **Desk** — create Lead manually (CRM / Automystics CRM workspace).  
2. **Website** — public Web Form `/lead-enquiry` (`website-enquiry`).  
3. **API** — `POST /api/method/automystics_crm.api.lead.create_website_lead`  
   - Required: `first_name`, `email_id`  
   - Optional: `last_name`, `mobile_no`, `company_name`, `requirement`, UTM fields  
   - `honeypot` must be empty  
   - Rate limit: 10 submissions / IP / hour  

## Duplicate rules

Open Leads (not Converted / Do Not Contact) cannot share the same email or mobile digits unless **Allow Duplicate Contact** is set by System Manager / CRM Admin.

## Qualification

Use native `qualification_status` (Unqualified / In Process / Qualified) plus Automystics fields: score, priority, next follow-up, estimated value, requirement notes.

## Conversion path

Lead → Opportunity → Customer → Quotation → Sales Order → Project.

## Pipeline (Phase 4)

1. Set Opportunity `sales_stage` (Discovery → Verbal Commit; Closed Won/Lost auto-align with Converted/Lost).  
2. Capture decision makers, next action, estimated cost (Automystics fields). Native `competitors` Table MultiSelect remains the competitor list.  
3. Quotation Workflow `Automystics Quotation Approval`: Submit for Approval → Approve (Sales Manager if discount &lt; 10%) or Request Finance / Finance Approve if discount ≥ 10%.  
4. Contract Workflow `Automystics Contract Approval`; set SLA / renewal fields; expiry reminders at 30 days (renewal) and 7 days (end date).  
5. One Project per Sales Order / linked Opportunity (duplicate create blocked).  
6. On Sales Order submit, a Project is auto-created (Planning) unless **Skip Auto Project**; optional **Project Template** (IT / Networking / CCTV / Solar EPC packs).

## Automation (Phase 3–4)

| Artifact | Name |
|---|---|
| Assignment Rule | Automystics Lead Round Robin (enabled when Sales Users exist) |
| Notifications | New Lead Alert, Lead Owner Alert, Follow Up Due |
| Notifications | Contract Expiry Reminder / 7 Days; Quotation Pending Approval |
| Workflows | Automystics Quotation Approval; Automystics Contract Approval |
| Daily job | Lead age + score refresh + follow-up ToDos |
| Sales Stages | Discovery … Closed Won / Closed Lost |
