# CRM Project Known Issues / Limitations

**Updated:** 2026-12-03 (Asia/Calcutta)

| ID | Severity | Item | Mitigation |
|---|---|---|---|
| KI-01 | Info | `automystics_crm` on staging only (ephemeral container copy until compose mount) | Add persistent mount like HRMS before production install |
| KI-02 | Info | UTM analytics sections hidden on Lead/Opportunity/Quotation | Unhide in Phase 3/4 when attribution ships |
| KI-03 | Info | No CRM/PM Workflows on production yet | Phases 4–6 |
| KI-04 | Medium | Hostinger KVM4 below dual-VPS brief | Option 1 OK for Stage 1; Option 2 later |
| KI-05 | High if ignored | Installing Frappe CRM would duplicate pipeline | Forbidden by architecture audit |
