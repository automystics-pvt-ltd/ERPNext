#!/usr/bin/env bash
# Complete ERPNext setup wizard for erp360 (India / Automystics).
set -euo pipefail
COMPOSE_FILE="${COMPOSE_FILE:-/opt/erp360/docker-compose.yml}"
PROJECT="${PROJECT:-erp360}"
SITE="${SITE:-erp360.automystics.tech}"

docker compose -p "$PROJECT" -f "$COMPOSE_FILE" exec -T backend bash -lc "
cd /home/frappe/frappe-bench
bench --site '$SITE' execute frappe.desk.page.setup_wizard.setup_wizard.setup_complete --args '[{\"language\": \"English\", \"country\": \"India\", \"timezone\": \"Asia/Kolkata\", \"currency\": \"INR\", \"full_name\": \"Automystics Admin\", \"email\": \"automystics.com@gmail.com\", \"company_name\": \"Automystics Pvt Ltd\", \"company_abbr\": \"AM\", \"chart_of_accounts\": \"Standard\", \"fy_start_date\": \"2026-04-01\", \"fy_end_date\": \"2027-03-31\", \"bank_account\": \"Primary Bank\", \"setup_website\": 0}]'
"
