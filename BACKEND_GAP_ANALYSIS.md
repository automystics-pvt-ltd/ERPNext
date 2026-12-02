# Backend Gap Analysis

**Date:** 2026-12-02 (Asia/Calcutta)  
**Baseline:** Production erp360 + git `automystics_hrms` vs enterprise SaaS brief (5–20 companies, 500–2000 employees, 100+ concurrent, Hostinger VPS, multi-tenant).

Status key: `OK` · `PARTIAL` · `MISSING` · `BLOCKED` · `RISK`

## 1. Product / application gaps

| ID | Area | Status | Evidence | Recommendation |
|---|---|---|---|---|
| G-APP-01 | Habari / Company setup | MISSING | `setup_complete=0`, 0 companies | Complete wizard; seed first Company before any tenant work |
| G-APP-02 | `automystics_hrms` on prod | MISSING | Not in installed apps | Compatibility test on v16 staging site → install-app |
| G-APP-03 | `india_payroll` | MISSING | Not installed | Required for India statutory payroll; add after Company |
| G-APP-04 | Workflows on prod | MISSING | count=0 | Arrive with custom migrate/seed — review Leave/Expense/Payroll collisions |
| G-APP-05 | Demo seed API | RISK | `seed_demo_data` whitelist | Gate to System Manager + disable in prod config |
| G-APP-06 | Pilot vs prod version skew | RISK | `pyproject.toml` pins frappe/erpnext/hrms **≥17**; prod **16.x**; Python ≥3.14 | Retarget deps or upgrade stack; block install until green on matching versions |
| G-APP-07 | Custom DocPerm upgrade path | RISK | Insert-only if no perm exists | Document re-seed / manual perm sync for matrix changes |
| G-APP-08 | Empty `patches.txt` | PARTIAL | Schema via DocType JSON + install | Add explicit patches for any data migrations |

## 2. Multi-tenancy gaps

| ID | Area | Status | Recommendation |
|---|---|---|---|
| G-MT-01 | Site-per-customer provisioning | MISSING | Control-plane scripts: `bench new-site`, install apps, create Admin, backup hooks |
| G-MT-02 | Tenant registry (control plane) | MISSING | Separate DB/site or lightweight registry DocType **outside** customer data |
| G-MT-03 | Subscription / suspend / delete | MISSING | Site config flags + nginx deny + retention policy |
| G-MT-04 | Company-within-tenant | PARTIAL | Native multi-Company exists; unused until Habari done |
| G-MT-05 | Customer self-registration | MISSING | Defer until control plane + billing |

**Anti-pattern avoided:** do **not** add `customer_id` to every ERPNext DocType.

## 3. Database gaps

| ID | Area | Status | Recommendation |
|---|---|---|---|
| G-DB-01 | InnoDB buffer pool 128MB | RISK | Raise toward ~50–70% of DB container RAM with limits |
| G-DB-02 | Slow query log | MISSING | Enable with threshold; review monthly |
| G-DB-03 | Connection monitoring | PARTIAL | Defaults only |
| G-DB-04 | Host MariaDB `*:3306` | RISK | Firewall / bind 127.0.0.1; confirm CloudPanel needs |
| G-DB-05 | Separate DB VPS | MISSING | Stage 2 roadmap |
| G-DB-06 | Backup verification | MISSING | Automate `bench backup` + offsite + restore drill |

## 4. Security gaps

| ID | Area | Status | Recommendation |
|---|---|---|---|
| G-SEC-01 | MFA | PARTIAL | Use Frappe 2FA where available; enforce for System Managers |
| G-SEC-02 | Password policy | PARTIAL | System Settings; document org policy |
| G-SEC-03 | Rate limiting | PARTIAL | Framework rate limits exist; Redis flush during tests showed keys |
| G-SEC-04 | Secrets management | PARTIAL | Files on VPS only; no staged secret rotation runbook |
| G-SEC-05 | Attachment ACL tests | MISSING | Explicit tests for private files |
| G-SEC-06 | SMTP trust / DKIM | PARTIAL | Postfix works; add SPF (done) + DKIM/DMARC for SaaS |

## 5. API / jobs gaps

| ID | Area | Status | Recommendation |
|---|---|---|---|
| G-API-01 | Formal API inventory doc | PARTIAL | See `API_DOCUMENTATION.md` (custom inventory); expand REST matrix as APIs grow |
| G-API-02 | Idempotency for payroll submit | PARTIAL | Custom payroll_entry override exists in git |
| G-API-03 | Long jobs off request path | PARTIAL | Native queues; enforce for bulk imports |
| G-API-04 | Failed job monitoring | PARTIAL | `get_ops_status` in custom app; not on prod |

## 6. Infrastructure gaps

| ID | Area | Status | Recommendation |
|---|---|---|---|
| G-INF-01 | Staging environment | MISSING | Second site or second VPS |
| G-INF-02 | Monitoring (Prom/Grafana) | MISSING | Stage 2 |
| G-INF-03 | Automated offsite backups | MISSING | Daily + restore test |
| G-INF-04 | CI for custom app on v16 | PARTIAL | GitHub Actions in fork; not wired to erp360 |
| G-INF-05 | Hardware vs brief | PARTIAL | 4 vCPU / 15 GB vs 8/32 target — Option 1 budget only |
| G-INF-06 | Compose footgun | RISK | Document only `/opt/erp360/docker-compose.yml` |

## 7. Performance / scale gaps

| ID | Area | Status | Recommendation |
|---|---|---|---|
| G-PERF-01 | 25/50/100 concurrent user tests | MISSING | k6/Locust against staging |
| G-PERF-02 | Payroll 2000 employees | MISSING | After data + india_payroll |
| G-PERF-03 | N+1 / index review | MISSING | After real workload + slow log |
| G-PERF-04 | Claim “100+ concurrent supported” | BLOCKED | Forbidden until G-PERF-01 passes |

## 8. Documentation gaps (pre-this-PR)

Prior `HRMS_*.md` cover functional Pilot gaps. Enterprise backend set (`BACKEND_*`, `DATABASE_*`, `MULTI_TENANT_*`, Hostinger runbooks) was missing — addressed in this documentation phase.

## 9. Priority order

1. **P0** Finish Habari / Company; firewall MariaDB; backup+restore drill.  
2. **P0** Stage site: install `automystics_hrms` (+ `india_payroll` if India payroll required) on v16.  
3. **P1** MariaDB tuning; SMTP hardening; disable demo seed.  
4. **P1** Tenant control-plane design + first second-site dry run.  
5. **P2** Staging env, monitoring, load tests, DB split VPS.
