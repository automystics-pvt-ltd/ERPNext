#!/usr/bin/env bash
set -euo pipefail
COMPOSE_FILE=/opt/erp360/docker-compose.yml
PROJECT=erp360
SITE=erp360.automystics.tech
OFFSITE_DIR=/opt/erp360/backups/offsite
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$OFFSITE_DIR"
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend \
  bench --site "$SITE" backup --with-files
SRC=$(docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend bash -lc \
  "ls -1t /home/frappe/frappe-bench/sites/${SITE}/private/backups/*database.sql.gz | head -1" | tr -d "\r")
test -n "$SRC"
BASE=$(basename "$SRC")
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" cp "backend:${SRC}" "${OFFSITE_DIR}/${STAMP}-${BASE}"
gunzip -t "${OFFSITE_DIR}/${STAMP}-${BASE}"
find "$OFFSITE_DIR" -type f -mtime +14 -delete || true
echo OK "$STAMP" "$BASE" "$(stat -c%s "${OFFSITE_DIR}/${STAMP}-${BASE}")"
