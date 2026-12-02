# Monitoring and Logging

**Date:** 2026-12-02 (Asia/Calcutta)

## Hostinger / host
- VPS panel metrics: CPU, RAM, disk, bandwidth.
- Alert disk ≥ 80%, RAM sustained ≥ 90%.

## Application
- Frappe Error Log / Email Queue / RQ Failed Job.
- Custom Ops Digest (Automystics) once app installed.
- Access logs: CloudPanel NGINX.

## Database
- Enable slow query log (see DATABASE_PERFORMANCE_GUIDE).
- Track table sizes for high-churn DocTypes.
- Connections vs `max_connections`.

## Redis / queues
- `docker compose … ps` for queue-short/long/scheduler.
- Monitor failed jobs after payroll runs.

## SSL
- Certificate expiry (CloudPanel / Let's Encrypt renew).

## Stack to evaluate (Stage 2+)
Prometheus + node exporter + MariaDB exporter + Grafana on private network.
Do not log passwords, tokens, salary amounts, or GPS coordinates in clear text.
