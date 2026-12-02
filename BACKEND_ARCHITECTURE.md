# Backend Architecture

**Date:** 2026-12-02 (Asia/Calcutta)  
**Status:** Target architecture for Automystics ERP360 (Frappe/ERPNext) on Hostinger.

## Logical layers

### A. Frontend
- Frappe Desk + ERPNext/HRMS workspaces.
- Custom ESS `/ess` and persona `/hr-home` (from `automystics_hrms` when installed).
- HTTPS only; role-based Desk / website routes.

### B. Application
- Frappe + ERPNext + HRMS (+ `india_payroll` when needed).
- Custom app: DocTypes, whitelisted APIs, doc_events, schedulers, www pages.
- Gunicorn workers, Socket.IO, short/long Redis queues, scheduler.

### C. Data
- MariaDB InnoDB utf8mb4 — one database per Frappe site.
- Redis: cache vs queue separation.
- Files under `sites/<site>/private|public/files` (S3-capable later via hooks/config).

### D. Infrastructure
- Ubuntu LTS · Docker Compose (current) or bench · CloudPanel NGINX · TLS · Postfix/SMTP · backups · monitoring.

## Runtime diagram (Stage 1 — current + hardened)

```
Client → NGINX:443 → frontend:8080 → backend:8000
                              ↘ websocket:9000
backend/workers → MariaDB
               → redis-cache / redis-queue
               → SMTP (authenticated preferred)
```

## Principles
1. Native first; custom app for gaps only.  
2. Server-side permission checks on every whitelist.  
3. Site isolation for SaaS customers; Company isolation within a site.  
4. No secrets in git.  
5. Measure before scaling out.
