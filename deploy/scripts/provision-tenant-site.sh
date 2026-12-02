#!/usr/bin/env bash
# Thin site-per-customer provisioning (Model B). Run on the erp360 bench host.
# Usage: SITE=customer.example.com ADMIN_PASSWORD=... ./provision-tenant-site.sh
set -euo pipefail
COMPOSE_FILE="${COMPOSE_FILE:-/opt/erp360/docker-compose.yml}"
PROJECT="${PROJECT:-erp360}"
SITE="${SITE:?SITE required e.g. tenant.example.com}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:?ADMIN_PASSWORD required}"
APPS="${APPS:-erpnext hrms}"

docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend bash -lc "
  set -e
  cd /home/frappe/frappe-bench
  bench new-site '$SITE' --mariadb-root-password \"\$DB_PASSWORD\" --admin-password '$ADMIN_PASSWORD' --no-mariadb-socket || true
  for app in $APPS; do
    bench --site '$SITE' install-app \"\$app\" || true
  done
  bench --site '$SITE' set-config host_name 'https://$SITE'
  echo \"Provisioned $SITE\"
"
# Registry row is recorded by ops outside the tenant DB (see MULTI_TENANT_ARCHITECTURE.md).
echo "Register tenant in control-plane registry: site=$SITE status=active"
