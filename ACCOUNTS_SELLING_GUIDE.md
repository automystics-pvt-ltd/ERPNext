# Accounts & Selling Guide (erp360)

**Updated:** 2026-12-04 (Asia/Calcutta)  
**Stack:** Frappe 16.62 · ERPNext 16.61 · `automystics_crm` extensions (no parallel Accounts app)

## Module configuration (idempotent)

`ensure_accounts_selling()` (on install / migrate) configures:

| Area | What is set |
|---|---|
| Domains | Activate **Services**, **Distribution**, **Retail** (create Domain rows if missing) |
| Modules | Unblock Selling / Accounts / CRM / Automystics CRM / Projects / Stock / Buying / Portal / Contacts / Printing for users with commercial roles |
| Module Profile | **Automystics Commercial** (commercial modules not blocked) |
| Payment Terms | Net 7 / 15 / 30 + Advance 50 / Balance 50 templates |
| Terms | **Automystics Standard Terms** (selling) |
| Mode of Payment | Cash → default cash A/c; Cheque / Wire / Bank Draft / Credit Card → default bank A/c |
| Accounts Settings | Auto-fetch payment terms, show schedule in print, pull tax templates, auto-reconcile |
| Proforma | Enabled; Accounts Manager/User + CRM Admin + Business Owner DocPerms |
| Print defaults | Automystics Quotation / SI / Payment Receipt / Proforma as DocType defaults |
| Workspaces | Accounting, Selling, CRM, Automystics CRM, Project Management public + visible |
| Fiscal Year | Active FY linked to default company |

## Audit summary (AVAILABLE vs gap closed)

| Area | Native ERPNext | Automystics extension |
|---|---|---|
| Quotation lifecycle + print/email/PDF/amend | Yes | Workflow `Automystics Quotation Approval` (discount ≥10% → Finance); branded print + email template |
| Proforma Invoice (no GL / no AR) | Yes (`Proforma Invoice`, Selling) | Enabled in Selling Settings; Quotation/SO buttons; `custom_quotation` link; branded SO print used as PDF |
| Company logo | `Company.company_logo` + Letter Head | Validation (type/size/roles); Letter Head auto-synced from logo |
| Partial payments | Payment Entry + SI `outstanding_amount` / status | SI payment summary headline + custom fields; Record Payment button |
| Payment correction | Cancel / Amend Payment Entry | Documented; no direct overwrite of balances |
| Customer statement | AR / GL / Customer Ledger Summary | Script Report **Customer Account Statement** + Customer Account Summary API |
| Print formats | Classic/Modern stock | Automystics Quotation / Sales Invoice / Payment Receipt / Proforma |
| Email templates | Stock + Selling Settings proforma template | Automystics Quotation / Proforma / SI / Payment Receipt templates |

## Important design decisions

1. **No separate accounting module** — all work extends `automystics_crm` + native DocTypes.  
2. **Proforma is commercial only** — ERPNext `Proforma Invoice` submits to generate PDF from a Sales Order copy; it does **not** create GL, AR, or revenue. Tax Invoice = **Sales Invoice**.  
3. **Quotation → Proforma path** — Automystics button creates/reuses submitted Sales Order, then native `make_proforma_invoice`. Trace via `custom_quotation`.  
4. **Outstanding balances** — always from Sales Invoice / Payment Entry; custom fields are derived displays only.

## Desk links

| Surface | Path |
|---|---|
| CRM workspace | `/desk/automystics-crm` (Quotation, Proforma, SI, Payment Entry) |
| Company logo | Desk → Company → **Company Logo** |
| Selling Settings → Proforma | enable_proforma_invoice = 1 |
| Customer Account Statement | Report `Customer Account Statement` |
| Accounts Receivable | Standard ERPNext report |

## Workflows

### Quotation
Draft → (Workflow) Pending Approval / Finance → Approved → Submit → Partially Ordered / Ordered / Lost / Expired (native statuses).

### Commercial to tax invoice
```
Quotation (approved/submitted)
  → Sales Order (submitted)
      → Proforma Invoice (Issued PDF — no GL)
      → Payment Entry / Customer Advance (optional)
      → Sales Invoice (Tax Invoice — posts GL / AR)
          → Payment Entry (partials until Paid)
```

### Partial payment (example)
Invoice ₹1,00,000 → PE ₹30,000 → Outstanding ₹70,000 (Partly Paid) → PE ₹20,000 → ₹50,000 → PE ₹50,000 → Paid / Outstanding ₹0.

Use **Payment Entry** with references to the Sales Invoice. Do not edit submitted SI outstanding manually. To correct: Cancel PE (authorized) → create replacement PE.

## Email
Use Email Template:
- Automystics Quotation Email  
- Automystics Proforma Invoice Email (also Selling Settings.proforma_email_template)  
- Automystics Sales Invoice Email  
- Automystics Payment Receipt Email  

Attach PDF via standard Print → Email on each DocType; Proforma uses `send_proforma_email` after Issue.

**Note:** Issuing a Proforma (submit) renders PDF via Chromium. If the bench PDF service is unavailable, Automystics creates a **Draft** Proforma so the commercial record still exists — open it on Desk and Submit once PDF generation is healthy.

## Roles
Accounts Manager / System Manager — Company logo.  
Sales / Accounts — Proforma create.  
Accounts — Payment Entry cancel/amend.
