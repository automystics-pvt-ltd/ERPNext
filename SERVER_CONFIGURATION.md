# Server Configuration

**Date:** 2026-12-02 (Asia/Calcutta)

## Host
- Ubuntu 24.04 LTS, CloudPanel, Docker.
- Firewall: allow 80/443; deny 3306/6379/8090 from public (8090 already localhost-bound).

## Docker Compose env
- `/opt/erp360/.env`: `DB_PASSWORD`, `ADMIN_PASSWORD` (permissions 600).
- Never commit `.env`.

## MariaDB (container)
- utf8mb4, InnoDB.
- Tune buffer pool via compose `command:` or mountedcnf.
- Backups: `bench backup` and/or `mariadb-dump`.

## Redis
- Separate cache and queue containers (already).
- Do not expose to WAN.

## NGINX (CloudPanel)
- `server_name erp360.automystics.tech`
- `proxy_pass http://127.0.0.1:8090`
- TLS certificates under CloudPanel SSL path.

## Mail
- Prefer authenticated SMTP (Hostinger Email / transactional provider).
- Current: host Postfix for Docker bridge; SPF present for VPS IP.

## Timezone
- Application: Asia/Kolkata (set in System Settings when Habari completes).
