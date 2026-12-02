# Multi-Tenant Architecture

**Date:** 2026-12-02 (Asia/Calcutta)

## Models

### Model A — Shared site, multiple Companies
- One Frappe site / one DB.  
- Native `Company` + User Permissions / company field.  
- **Use when:** one customer owns related legal entities.  
- **Do not use alone for** unrelated SaaS customers (weaker isolation, shared apps/users blast radius).

### Model B — Site-per-customer (recommended for SaaS)
- Bench with `dns_multitenant` (already `true` on erp360 common config).  
- Each customer: site name, DB, files, site_config, backups.  
- Stronger isolation; independent restore/suspend.  
- **Use when:** independent paying organizations.

## Hybrid recommendation
- **SaaS customer** → Model B site.  
- **That customer's subsidiaries** → Model A Companies inside their site.

## Control plane (separate from tenant data)
Store only: customer id, site name, domains, plan, status, provisioned_at, backup locations, billing reference.  
Implement as: (1) private ops site, or (2) small external service calling Hostinger/VPS + `bench` over SSH.  
Never store tenant business documents in the control plane.

## Provisioning flow
1. Register customer (ops or API).  
2. `bench new-site <site> --install-app erpnext --install-app hrms …`  
3. Install `automystics_hrms` / `india_payroll` as contracted.  
4. Create Admin user; set `host_name`; TLS + DNS.  
5. Run seed (roles, not demo payroll).  
6. Activate; schedule backups.  

## Lifecycle
| Action | Mechanism |
|---|---|
| Suspend | Disable login / maintenance mode + billing flag |
| Restore | `bench restore` to staging then cutover |
| Deactivate | Suspend + retain backups |
| Delete | Soft-delete period → drop site/DB after legal retention |

## Anti-patterns
- Global `customer_id` on core DocTypes.  
- Shared DB schemas with manual row filters only.  
- Cross-tenant Redis key collisions (site-aware Frappe keys are OK; custom keys must include site).
