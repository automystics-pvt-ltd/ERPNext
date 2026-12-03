# Backend Known Issues

**Date:** 2026-12-02 (Asia/Calcutta)

| ID | Severity | Issue | Mitigation / status |
|---|---|---|---|
| K1 | Resolved | Habari incomplete | Company created |
| K2 | Resolved | custom app not on prod | Installed |
| K3 | Resolved | Host DB public bind | 127.0.0.1 + UFW deny |
| K4 | Resolved | v17-only pins | Widened to >=16,<18 |
| K5 | Resolved | Buffer pool 128MB | Now 4G |
| K6 | Med | Offsite = local disk path | Move copies to external object storage |
| K7 | Low | Admin `.env` drift history | Rotate if exposure suspected |
| K8 | Resolved | Payroll workflow collision risk | Opt-in via site_config |
| K9 | Resolved | Demo seed risk | Gated |
| K10 | Resolved | india_payroll missing | Installed 16.2.0 |
| K11 | Med | Full load tests incomplete | Staging Desk/API campaign |
| K12 | Low | Retention job misconfig risk | Review policies before enable destructive actions |
| K13 | Info | Tenant control plane thin | Scripts only; no billing UI |
| K14 | Info | Administrator email reset | Use System Manager user |
| K15 | Info | Staging has no public DNS | Internal site name only |
| K16 | Low | Prom/Grafana absent | Stage 2 |
| K17 | Low | DKIM not configured | Prefer authenticated SMTP + DKIM |
| K18 | Resolved | Tax Regime Selector ESM SyntaxError | esbuild IIFE bundle via ensure-hrms |
| K19 | Resolved | Missing HRMS page-island assets | Built + mounted shared page-island volume |
| K20 | Resolved | Truncated assets.json dropped hrms.bundle.js | rebuild/restore assets.json.full + redis flush |
| K21 | Resolved | Leave/Payroll blocked by missing masters | ensure_site_masters seeds Holiday/Leave/SSA/Payroll Period |
