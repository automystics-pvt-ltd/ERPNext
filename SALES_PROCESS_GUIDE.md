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

Lead → Opportunity → Customer → Quotation → Sales Order → Project (later phases add approval workflows).

## Automation (Phase 3)

| Artifact | Name |
|---|---|
| Assignment Rule | Automystics Lead Round Robin (enabled when Sales Users exist) |
| Notifications | New Lead Alert, Lead Owner Alert, Follow Up Due |
| Daily job | Lead age + score refresh + follow-up ToDos |
