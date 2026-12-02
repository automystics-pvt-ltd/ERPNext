#!/usr/bin/env bash
set -euo pipefail
cd /home/frappe/frappe-bench
mkdir -p /home/frappe/logs /home/frappe/frappe-bench/logs || true
if [ -d apps/hrms ]; then
  ./env/bin/pip install -q -e apps/hrms || true
  grep -qx hrms sites/apps.txt || echo hrms >> sites/apps.txt
  mkdir -p assets
  ln -sfn /home/frappe/frappe-bench/apps/hrms/hrms/public assets/hrms
  if [ -f apps/hrms/.erp360/assets.json ]; then
    cp -f apps/hrms/.erp360/assets.json assets/assets.json || true
    cp -f apps/hrms/.erp360/assets-rtl.json assets/assets-rtl.json 2>/dev/null || true
  fi
fi

# automystics_hrms (custom app)
if [ -d /home/frappe/frappe-bench/apps/automystics_hrms ]; then
  cd /home/frappe/frappe-bench
  ./env/bin/pip install -e apps/automystics_hrms --quiet || ./env/bin/pip install -e apps/automystics_hrms
  grep -qxF automystics_hrms sites/apps.txt || echo automystics_hrms >> sites/apps.txt
fi


if [ -d /home/frappe/frappe-bench/apps/india_payroll ]; then
  cd /home/frappe/frappe-bench
  ./env/bin/pip install -e apps/india_payroll --quiet || ./env/bin/pip install -e apps/india_payroll
  grep -qxF india_payroll sites/apps.txt || echo india_payroll >> sites/apps.txt
fi

exec "$@"
