# Backend Gap Analysis

**Date:** 2026-12-02 (Asia/Calcutta)  
**Baseline:** Production erp360 after gap-closure implementation.

Status key: `OK` · `PARTIAL` · `MISSING` · `BLOCKED` · `RISK`

## 1. Product / application gaps

| ID | Area | Status | Evidence | Notes |
|---|---|---|---|---|
| G-APP-01 | Habari / Company setup | **OK** | `setup_complete=1`, Company `Automystics Pvt Ltd` | Completed via setup wizard API |
| G-APP-02 | `automystics_hrms` on prod | **OK** | Installed `0.0.1` | Mounted under `/opt/erp360/persistent/apps` |
| G-APP-03 | `india_payroll` | **OK** | Installed `16.2.0` | version-16 branch |
| G-APP-04 | Workflows on prod | **OK** | Leave / Attendance Correction / Expense Claim active | Payroll Entry workflow opt-in only |
| G-APP-05 | Demo seed API | **OK** | PermissionError on prod hostname | Requires `allow_automystics_demo_seed` |
| G-APP-06 | Version skew | **OK** | `pyproject.toml` now `>=16,<18` | Matches erp360 16.x |
| G-APP-07 | Custom DocPerm upgrade | **OK** | `automystics_force_perm_sync` force path | Default still insert-only |
| G-APP-08 | Empty `patches.txt` | **OK** | post_model_sync checkin fields patch | |

## 2. Multi-tenancy gaps

| ID | Area | Status | Notes |
|---|---|---|---|
| G-MT-01 | Site-per-customer provisioning | **PARTIAL** | `deploy/scripts/provision-tenant-site.sh` + staging site created |
| G-MT-02 | Tenant registry | **PARTIAL** | Ops registry pattern documented; script echoes registration |
| G-MT-03 | Suspend / delete | **PARTIAL** | Documented lifecycle; not full automation UI |
| G-MT-04 | Company-within-tenant | **OK** | Native multi-Company; first company live |
| G-MT-05 | Customer self-registration | MISSING | Deferred until billing |

## 3. Database gaps

| ID | Area | Status | Notes |
|---|---|---|---|
| G-DB-01 | InnoDB buffer pool | **OK** | `4294967296` (4G) |
| G-DB-02 | Slow query log | **OK** | `slow_query_log=ON` |
| G-DB-03 | Connection monitoring | **PARTIAL** | `max_connections=200`; exporters still Stage 2 |
| G-DB-04 | Host DB `*:3306` | **OK** | Bound `127.0.0.1` + UFW deny 3306 |
| G-DB-05 | Separate DB VPS | MISSING | Stage 2 roadmap (Option 2) |
| G-DB-06 | Backup verification | **OK** | Daily cron + gunzip -t offsite copy |

## 4. Security gaps

| ID | Area | Status | Notes |
|---|---|---|---|
| G-SEC-01 | MFA | PARTIAL | Enable 2FA for System Managers in Desk |
| G-SEC-02 | Password policy | PARTIAL | System Settings available; org policy in SECURITY doc |
| G-SEC-03 | Rate limiting | PARTIAL | Framework defaults |
| G-SEC-04 | Secrets management | PARTIAL | `.env`  on VPS; rotation runbook documented |
| G-SEC-05 | Attachment ACL tests | **OK** | `test_private_file_acl.py` added |
| G-SEC-06 | SMTP / DKIM | PARTIAL | Postfix+SPF work; DKIM still recommended |

## 5. API / jobs gaps

| ID | Area | Status | Notes |
|---|---|---|---|
| G-API-01 | API inventory | **OK** | `API_DOCUMENTATION.md` |
| G-API-02 | Payroll idempotency | PARTIAL | Custom override present |
| G-API-03 | Long jobs off request path | PARTIAL | Native queues |
| G-API-04 | Failed job monitoring | **OK** | Ops API installed with app |

## 6. Infrastructure gaps

| ID | Area | Status | Notes |
|---|---|---|---|
| G-INF-01 | Staging environment | **PARTIAL** | Site `staging.erp360.local` (frappe+erpnext); no public DNS yet |
| G-INF-02 | Prometheus/Grafana | MISSING | Stage 2 |
| G-INF-03 | Automated offsite backups | **PARTIAL** | Local offsite dir + cron; external object storage still recommended |
| G-INF-04 | CI for custom app on v16 | PARTIAL | Pins fixed; wire CI next |
| G-INF-05 | Hardware vs brief | PARTIAL | KVM4 Option 1 |
| G-INF-06 | Compose footgun | **OK** | Documented + repo copy under `deploy/hostinger/` |

## 7. Performance / scale gaps

| ID | Area | Status | Notes |
|---|---|---|---|
| G-PERF-01 | 25/50/100 concurrent | **PARTIAL** | Light `/login` smoke at 25/50; full Desk/API load still required |
| G-PERF-02 | Payroll 2000 employees | MISSING | Needs synthetic data campaign |
| G-PERF-03 | N+1 / index review | MISSING | After slow-log volume |
| G-PERF-04 | Claim 100+ concurrent | **BLOCKED** | Still forbidden until full load test |

## 8. Remaining intentional deferrals

- Separate DB VPS purchase / Prometheus stack / full 100 VU Desk load / SaaS self-registration UI.
