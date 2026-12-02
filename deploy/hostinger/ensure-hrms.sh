#!/usr/bin/env bash
set -euo pipefail
cd /home/frappe/frappe-bench
mkdir -p /home/frappe/logs /home/frappe/frappe-bench/logs || true
ASSETS_ROOT=/home/frappe/frappe-bench/assets
if [ -d /home/frappe/frappe-bench/sites/assets ] && [ ! -L /home/frappe/frappe-bench/sites/assets ]; then
  ASSETS_ROOT=/home/frappe/frappe-bench/sites/assets
fi
mkdir -p "$ASSETS_ROOT" "$ASSETS_ROOT/js"

if [ -d apps/hrms ]; then
  ./env/bin/pip install -q -e apps/hrms || true
  grep -qx hrms sites/apps.txt || echo hrms >> sites/apps.txt
  ln -sfn /home/frappe/frappe-bench/apps/hrms/hrms/public "$ASSETS_ROOT/hrms"
fi

if [ -d apps/india_payroll ]; then
  ./env/bin/pip install -e apps/india_payroll --quiet || ./env/bin/pip install -e apps/india_payroll
  grep -qxF india_payroll sites/apps.txt || echo india_payroll >> sites/apps.txt
  ln -sfn /home/frappe/frappe-bench/apps/india_payroll/india_payroll/public "$ASSETS_ROOT/india_payroll"
  IPJS=apps/india_payroll/india_payroll/public/js
  # Prefer previously published concatenated sources if present (no bare import stubs)
  if [ -f "$IPJS/telemetry.js" ] && ! grep -q "erp360 concatenated" "$IPJS/india_payroll.bundle.js" 2>/dev/null; then
    {
      echo "/* erp360 concatenated india_payroll bundle */"
      cat "$IPJS/telemetry.js"; echo
      cat "$IPJS/traces.js"; echo
    } > "$ASSETS_ROOT/js/india_payroll.bundle.js"
    cp -f "$ASSETS_ROOT/js/india_payroll.bundle.js" "$IPJS/india_payroll.bundle.js"
  elif [ -f "$IPJS/india_payroll.bundle.js" ]; then
    cp -f "$IPJS/india_payroll.bundle.js" "$ASSETS_ROOT/js/india_payroll.bundle.js"
  fi
  if [ -d "$IPJS/tax_regime_selector" ] && ! grep -q "erp360 concatenated" "$IPJS/tax_regime_selector.bundle.js" 2>/dev/null; then
    {
      echo "/* erp360 concatenated tax_regime_selector bundle */"
      cat "$IPJS/tax_regime_selector/"*.js
      echo
      echo 'frappe.provide("india_payroll.ui");'
      echo 'window.india_payroll = window.india_payroll || {};'
      echo 'window.india_payroll.ui = window.india_payroll.ui || {};'
      echo 'if (typeof TaxRegimeSelector !== "undefined") { window.india_payroll.ui.TaxRegimeSelector = TaxRegimeSelector; }'
    } > "$ASSETS_ROOT/js/tax_regime_selector.bundle.js"
    cp -f "$ASSETS_ROOT/js/tax_regime_selector.bundle.js" "$IPJS/tax_regime_selector.bundle.js"
  elif [ -f "$IPJS/tax_regime_selector.bundle.js" ]; then
    cp -f "$IPJS/tax_regime_selector.bundle.js" "$ASSETS_ROOT/js/tax_regime_selector.bundle.js"
  fi
  if [ -f apps/india_payroll/.erp360/assets.json ]; then
    cp -f apps/india_payroll/.erp360/assets.json "$ASSETS_ROOT/assets.json" || true
    cp -f apps/india_payroll/.erp360/assets-rtl.json "$ASSETS_ROOT/assets-rtl.json" 2>/dev/null || true
  fi
fi

if [ -d apps/automystics_hrms ]; then
  ./env/bin/pip install -e apps/automystics_hrms --quiet || ./env/bin/pip install -e apps/automystics_hrms
  grep -qxF automystics_hrms sites/apps.txt || echo automystics_hrms >> sites/apps.txt
  if [ -d apps/automystics_hrms/automystics_hrms/public ]; then
    ln -sfn /home/frappe/frappe-bench/apps/automystics_hrms/automystics_hrms/public \
      "$ASSETS_ROOT/automystics_hrms"
  fi
fi

exec "$@"
