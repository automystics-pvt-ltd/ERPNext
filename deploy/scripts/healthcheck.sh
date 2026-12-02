#!/usr/bin/env bash
set -euo pipefail
COMPOSE_FILE="${COMPOSE_FILE:-/opt/erp360/docker-compose.yml}"
PROJECT="${PROJECT:-erp360}"
SITE="${SITE:-erp360.automystics.tech}"
curl -fsS -o /dev/null -w "login=%{http_code}\n" "https://${SITE}/login"
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" ps
docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend \
  bench --site "$SITE" list-apps
