#!/usr/bin/env bash
# Build Frappe/HRMS page islands inside the erp360 backend container and
# persist them under /opt/erp360/persistent/shared-assets/page-island.
set -euo pipefail
COMPOSE_FILE=${COMPOSE_FILE:-/opt/erp360/docker-compose.yml}
PROJECT=${PROJECT:-erp360}
OUT=/opt/erp360/persistent/shared-assets/page-island
mkdir -p "$OUT"

docker compose -f "$COMPOSE_FILE" -p "$PROJECT" exec -T backend bash -lc '
  if [ ! -x /tmp/node/bin/node ]; then
    curl -fsSL https://nodejs.org/dist/v24.11.0/node-v24.11.0-linux-x64.tar.gz -o /tmp/node.tar.gz
    mkdir -p /tmp/node && tar -xzf /tmp/node.tar.gz -C /tmp/node --strip-components=1
  fi
  export PATH=/tmp/node/bin:$PATH
  corepack enable >/dev/null 2>&1 || true
  corepack prepare yarn@1.22.22 --activate >/dev/null 2>&1 || true
  cd /home/frappe/frappe-bench
  bench --site all execute frappe.bundler.build_page_islands --kwargs "{\"built_apps\": [\"frappe\", \"hrms\"]}"
'

docker cp "${PROJECT}-backend-1:/home/frappe/frappe-bench/apps/frappe/frappe/public/dist/page-island/." "$OUT/"
echo "Page islands synced to $OUT"
