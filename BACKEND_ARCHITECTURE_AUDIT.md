# Backend Architecture Audit

**Audit date:** 2026-12-02 (Asia/Calcutta)  
**Production site:** `https://erp360.automystics.tech`  
**Git repo:** `automystics-pvt-ltd/ERPNext` (sparse islands + `automystics_hrms` + Hostinger metadata)  
**Method:** Live Docker/MariaDB/NGINX inspection on Hostinger VPS `srv1609330` + in-repo custom app inventory. No destructive changes.

## 1. Stack versions (production)

| Component | Version / value | Notes |
|---|---|---|
| Frappe Framework | **16.62.0** | Image `frappe/erpnext:v16.61.0` bench |
| ERPNext | **16.61.0** | Installed on site |
| Frappe HR (`hrms`) | **16.60.1** (version-16) | Bind-mounted from `/opt/erp360/persistent/apps/hrms` |
| `india_payroll` | **Not installed** | Present in Pilot HRMS docs; absent on erp360 |
| `automystics_hrms` | **In git only** | **Not installed** on production site |
| Python | **3.14.10** | Inside containers |
| Node.js | Present in image for asset builds | Frontend serves built assets |
| MariaDB | **11.8.10** (Docker `mariadb:11.8`) | utf8mb4; InnoDB |
| Redis | **6.2-alpine** ×2 | `redis-cache`, `redis-queue` |
| NGINX (edge) | **1.30.4** (CloudPanel host) | TLS termination → `127.0.0.1:8090` |
| Docker | 29.8.2 | Compose project `erp360` |

## 2. Host infrastructure (as-is)

| Resource | Observed | Spec in enterprise brief | Gap |
|---|---|---|---|
| vCPU | **4** | App 8 / DB 4 | Below Stage-2 app target |
| RAM | **15 GiB** | App 32 / DB 16 | Single-box Option 1 only |
| Disk | **193 GB** NVMe (~70 GB used) | 400+200 | Headroom for now |
| Plan | Hostinger **KVM 4** | Larger split VPSes | Vertical upgrade later |
| OS | Ubuntu 24.04 + CloudPanel | Ubuntu LTS | OK |

## 3. Deployment topology (as-is)

```
Internet
  → CloudPanel NGINX :443 (Let's Encrypt)
    → Docker frontend NGINX 127.0.0.1:8090
      → backend:8000 (Gunicorn)
      → websocket:9000
  → MariaDB container (compose network only for app)
  → Redis cache + queue (compose network)
  → queue-short / queue-long / scheduler
Host Postfix :25 ← Docker bridge (outbound mail)
```

- Compose file of record: `/opt/erp360/docker-compose.yml` (HRMS bind mounts + `ensure-hrms.sh`).
- **Do not** recreate with stock `frappe_docker/pwd.yml` (drops mounts, remaps `:8080`).
- Site: `erp360.automystics.tech` · DB name `_300acb36a642febb` · `dns_multitenant: true` in common config.

## 4. Application state (production)

| Item | Value |
|---|---|
| Installed apps | `frappe`, `erpnext`, `hrms` only |
| Habari / setup | `setup_complete = 0` |
| Companies | **0** |
| Employees | **0** |
| Enabled users | 3 (Administrator, Guest, `automystics.com@gmail.com`) |
| DocTypes (all) | ~1028 (framework + ERPNext + HRMS) |
| Custom Fields | 56 (mostly standard install) |
| Workflows | **0** on production |
| Server Scripts | 0 |
| Scheduled Job Types | 103 (framework defaults) |
| Email | `ERP360 Outgoing` → Postfix `172.18.0.1:25` verified |

## 5. Custom application (repository)

`automystics_hrms` is the approved custom layer (no core forks). See `EXISTING_BACKEND_INVENTORY.md`.

`pyproject.toml` pins frappe/erpnext/hrms **`>=17.0.0-dev,<18`** and Python **≥3.14**; production is **v16**. `india_payroll` is optional (not in `required_apps`). Compatibility must be re-validated / pins retargeted before install-app. Install also seeds workflows on Leave/Expense/Payroll Entry — review for UX collisions.

## 6. Security observations

| Finding | Severity | Notes |
|---|---|---|
| Host `mysqld` listens on `*:3306` | **High** | CloudPanel MariaDB on host, separate from Docker DB; must firewall / bind localhost |
| Docker DB not published to host ports | OK | App uses compose DNS `db:3306` |
| Secrets in `/opt/erp360/.env` + `/root/erp360-credentials.txt` | Medium | Not in git; rotate if leaked into agent logs |
| Administrator password-reset email skipped by Frappe | Info | By design; use non-Administrator System Manager |
| Outbound mail via open Postfix from Docker | Medium | Works; prefer authenticated SMTP/DKIM for SaaS |
| `seed_demo_data` whitelist in custom app | Medium | Must be disabled / role-gated in production |
| Habari incomplete | Medium | No Company yet — finish setup before load/tenant work |

## 7. MariaDB tuning (observed)

| Variable | Value | Comment |
|---|---|---|
| `character_set_server` | utf8mb4 | Correct |
| `innodb_buffer_pool_size` | **128 MB** | Far too small for 15 GB RAM; raise carefully for Docker cgroup |
| `max_connections` | 151 | Default; OK for Stage 1 |

## 8. What already exists in standard product

Reuse without reimplementation: Employee, Attendance, Leave, Shift, Payroll Entry/Slip, Expense Claim, Recruitment, Appraisal, Training, Assets, Accounting, Permissions, Email Queue, Workflows, File attachments, multi-Company on one site, multi-site on one bench (`dns_multitenant`).

## 9. Risks before any refactor

1. Installing `automystics_hrms` without v16 compatibility testing.
2. Completing Habari / creating Company without backup.
3. Raising InnoDB buffer pool without Docker memory limits.
4. Opening MariaDB to public internet (host listener).
5. Blind Frappe/ERPNext major upgrades.
6. Confusing Pilot (v17) docs with production (v16).

## 10. Audit conclusion

Production is a **working Stage-1 Docker ERPNext+HRMS site** on a single Hostinger VPS, with TLS and outbound mail. It is **not yet** SaaS-ready: no completed company setup, custom app not deployed, DB under-tuned, host MariaDB exposure, no verified backup/restore drill, no load tests, no tenant control plane.

**Next:** inventory → gap analysis → implementation plan (no destructive migrations in this phase).
