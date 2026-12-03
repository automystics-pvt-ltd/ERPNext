#!/usr/bin/env bash
set -euo pipefail
cd /home/frappe/frappe-bench
mkdir -p /home/frappe/logs /home/frappe/frappe-bench/logs || true
ASSETS_ROOT=/home/frappe/frappe-bench/assets
if [ -d /home/frappe/frappe-bench/sites/assets ] && [ ! -L /home/frappe/frappe-bench/sites/assets ]; then
  ASSETS_ROOT=/home/frappe/frappe-bench/sites/assets
fi
mkdir -p "$ASSETS_ROOT" "$ASSETS_ROOT/js"

restore_assets_json() {
  # Prefer a known-good full assets map persisted on the shared sites volume /
  # host mount. Fall back to scanning dist hashes.
  local shared_full=""
  for candidate in \
    /opt/erp360/persistent/shared-assets/assets.json.full \
    /home/frappe/frappe-bench/sites/_erp360/assets.json \
    "$ASSETS_ROOT/../_erp360/assets.json"
  do
    if [ -f "$candidate" ] && grep -q 'hrms.bundle.js' "$candidate" 2>/dev/null; then
      shared_full=$candidate
      break
    fi
  done
  if [ -n "$shared_full" ]; then
    cp -f "$shared_full" "$ASSETS_ROOT/assets.json" || true
  elif [ -f /usr/local/bin/rebuild_assets_json.py ]; then
    python3 /usr/local/bin/rebuild_assets_json.py || true
  elif [ -f /home/frappe/frappe-bench/apps/automystics_hrms/../../deploy/scripts/rebuild_assets_json.py ]; then
    true
  fi
  # Always ensure critical keys exist after restore/merge steps later.
}

merge_assets_json() {
  # Merge selected keys into assets.json without wiping island hashes.
  local patch_file="$1"
  local target="$ASSETS_ROOT/assets.json"
  [ -f "$patch_file" ] || return 0
  python3 - "$patch_file" "$target" <<'PY' || true
import json, sys, os
src, dst = sys.argv[1], sys.argv[2]
with open(src) as f:
    patch = json.load(f)
base = {}
if os.path.exists(dst):
    with open(dst) as f:
        base = json.load(f)
# Only overlay india_payroll / tax_regime keys from the patch file.
keys = [k for k in patch if "india_payroll" in k or "tax_regime" in k]
for k in keys:
    base[k] = patch[k]
# Ensure expected bundle paths exist even if patch is incomplete.
base.setdefault("india_payroll.bundle.js", "/assets/js/india_payroll.bundle.js")
base.setdefault("tax_regime_selector.bundle.js", "/assets/js/tax_regime_selector.bundle.js")
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(dst, "w") as f:
    json.dump(base, f, indent=1, sort_keys=True)
    f.write("\n")
PY
}

sync_page_islands() {
  # Prod image layers do not share apps/frappe between containers. Persist built
  # page islands under sites/_erp360/page-island (shared volume) and sync in.
  local shared="$ASSETS_ROOT/../_erp360/page-island"
  # Also accept host-mounted shared path if present via bind.
  if [ -d /opt/erp360/persistent/shared-assets/page-island ]; then
    shared=/opt/erp360/persistent/shared-assets/page-island
  elif [ -d /home/frappe/frappe-bench/sites/_erp360/page-island ]; then
    shared=/home/frappe/frappe-bench/sites/_erp360/page-island
  fi
  local dest=apps/frappe/frappe/public/dist/page-island
  mkdir -p "$dest" || true
  # If page-island is already bind-mounted from shared-assets, skip copy.
  if [ -d "$shared" ] && [ "$(readlink -f "$shared" 2>/dev/null || true)" = "$(readlink -f "$dest" 2>/dev/null || true)" ]; then
    :
  elif [ -d "$shared" ] && ls "$shared"/*.js >/dev/null 2>&1; then
    cp -a "$shared"/. "$dest"/ 2>/dev/null || cp -rf "$shared"/. "$dest"/ 2>/dev/null || true
  fi
  # Rewrite assets.json island entries from on-disk files when present.
  python3 - "$ASSETS_ROOT/assets.json" "$dest" <<'PY' || true
import json, os, sys, glob
assets_path, dest = sys.argv[1], sys.argv[2]
assets = {}
if os.path.exists(assets_path):
    with open(assets_path) as f:
        assets = json.load(f)
# Prefer hashed files currently on disk
mapping = {
    "frappe.page.notifications.island.js": "frappe.page.notifications.island.*.js",
    "frappe.page.profile.island.js": "frappe.page.profile.island.*.js",
    "frappe.page.search.island.js": "frappe.page.search.island.*.js",
    "hrms.page.employee-profile.island.js": "hrms.page.employee-profile.island.*.js",
    "hrms.page.organizational-chart.island.js": "hrms.page.organizational-chart.island.*.js",
}
css_glob = "frappe.island.*.css"
css_files = sorted(glob.glob(os.path.join(dest, css_glob)), key=os.path.getmtime, reverse=True)
css_url = None
if css_files:
    # Prefer the build that matches current hrms islands when present
    prefer = [p for p in css_files if "_MT0Dlhc" in p or os.path.basename(p).startswith("frappe.island.")]
    css_url = "/assets/frappe/dist/page-island/" + os.path.basename(prefer[0] if prefer else css_files[0])
for key, pattern in mapping.items():
    files = sorted(glob.glob(os.path.join(dest, pattern)), key=os.path.getmtime, reverse=True)
    if not files:
        continue
    assets[key] = "/assets/frappe/dist/page-island/" + os.path.basename(files[0])
    css_key = key.replace(".js", ".css")
    if css_url:
        assets[css_key] = css_url
os.makedirs(os.path.dirname(assets_path), exist_ok=True)
with open(assets_path, "w") as f:
    json.dump(assets, f, indent=1, sort_keys=True)
    f.write("\n")
PY
}

bundle_tax_regime() {
  local IPJS=apps/india_payroll/india_payroll/public/js
  local out="$ASSETS_ROOT/js/tax_regime_selector.bundle.js"
  mkdir -p "$ASSETS_ROOT/js"

  # Prefer a previously built IIFE (no bare import/export).
  if [ -f "$IPJS/tax_regime_selector.bundle.js" ] && ! grep -qE '^import |^export ' "$IPJS/tax_regime_selector.bundle.js" 2>/dev/null; then
    cp -f "$IPJS/tax_regime_selector.bundle.js" "$out"
    return 0
  fi

  # If node+esbuild available, bundle ESM sources into a classic IIFE.
  if command -v node >/dev/null 2>&1 && [ -d "$IPJS/tax_regime_selector" ]; then
    local entry=/tmp/tax_regime_entry.js
    cat > "$entry" <<EOF
import { TaxRegimeSelector } from "$(pwd)/$IPJS/tax_regime_selector/controller.js";
window.india_payroll = window.india_payroll || {};
window.india_payroll.ui = window.india_payroll.ui || {};
window.india_payroll.ui.TaxRegimeSelector = TaxRegimeSelector;
EOF
    if command -v esbuild >/dev/null 2>&1; then
      esbuild "$entry" --bundle --format=iife --platform=browser --outfile="$out" >/dev/null 2>&1 || true
    elif [ -x /tmp/node/bin/esbuild ] || [ -x /tmp/node/lib/node_modules/esbuild/bin/esbuild ]; then
      /tmp/node/bin/esbuild "$entry" --bundle --format=iife --platform=browser --outfile="$out" >/dev/null 2>&1 || true
    fi
    if [ -f "$out" ] && ! grep -qE '^import |^export ' "$out" 2>/dev/null; then
      cp -f "$out" "$IPJS/tax_regime_selector.bundle.js"
      return 0
    fi
  fi

  # Last resort: tiny stub so Desk does not throw SyntaxError.
  cat > "$out" <<'EOF'
/* erp360 tax_regime_selector stub — rebuild with esbuild for full UI */
window.india_payroll = window.india_payroll || {};
window.india_payroll.ui = window.india_payroll.ui || {};
window.india_payroll.ui.TaxRegimeSelector = class TaxRegimeSelector {
  constructor(wrapper) {
    const page = frappe.ui.make_app_page({
      parent: wrapper,
      title: __("Tax Regime Selector"),
      single_column: true,
    });
    $(page.main).html(
      `<div class="msgprint" style="padding:2rem">
        ${__("Tax Regime Selector assets need a production JS rebuild (esbuild).")}
      </div>`
    );
  }
};
EOF
  cp -f "$out" "$IPJS/tax_regime_selector.bundle.js" 2>/dev/null || true
}

restore_assets_json

if [ -d apps/hrms ]; then
  ./env/bin/pip install -q -e apps/hrms || true
  grep -qx hrms sites/apps.txt || echo hrms >> sites/apps.txt
  ln -sfn /home/frappe/frappe-bench/apps/hrms/hrms/public "$ASSETS_ROOT/hrms"
  if [ -f apps/hrms/.erp360/assets.json ]; then
    # Restore hrms.bundle.js / css mappings without wiping the rest of assets.json
    python3 - "$ASSETS_ROOT/assets.json" apps/hrms/.erp360/assets.json <<'PY' || true
import json, os, sys, glob
dst, src = sys.argv[1], sys.argv[2]
base = {}
if os.path.exists(dst):
    with open(dst) as f:
        base = json.load(f)
with open(src) as f:
    patch = json.load(f)
for k, v in patch.items():
    if k.startswith("hrms.") or k.endswith(".bundle.js") or k.endswith(".bundle.css"):
        if "hrms" in k or k in ("interview.bundle.js", "performance.bundle.js"):
            base[k] = v
# Prefer on-disk hashed bundles
for pattern, key in [
    ("apps/hrms/hrms/public/dist/js/hrms.bundle.*.js", "hrms.bundle.js"),
    ("apps/hrms/hrms/public/dist/css/hrms.bundle.*.css", "hrms.bundle.css"),
    ("apps/hrms/hrms/public/dist/js/interview.bundle.*.js", "interview.bundle.js"),
    ("apps/hrms/hrms/public/dist/js/performance.bundle.*.js", "performance.bundle.js"),
]:
    files = sorted(glob.glob(pattern), key=os.path.getmtime, reverse=True)
    if files:
        base[key] = files[0].replace("apps/hrms/hrms/public", "/assets/hrms")
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(dst, "w") as f:
    json.dump(base, f, indent=1, sort_keys=True)
    f.write("\n")
PY
  fi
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
  bundle_tax_regime
  if [ -f apps/india_payroll/.erp360/assets.json ]; then
    merge_assets_json apps/india_payroll/.erp360/assets.json
  else
    # Still ensure india_payroll / tax_regime keys exist.
    python3 - "$ASSETS_ROOT/assets.json" <<'PY' || true
import json, os, sys
dst = sys.argv[1]
base = {}
if os.path.exists(dst):
    with open(dst) as f:
        base = json.load(f)
base.setdefault("india_payroll.bundle.js", "/assets/js/india_payroll.bundle.js")
base.setdefault("tax_regime_selector.bundle.js", "/assets/js/tax_regime_selector.bundle.js")
os.makedirs(os.path.dirname(dst), exist_ok=True)
with open(dst, "w") as f:
    json.dump(base, f, indent=1, sort_keys=True)
    f.write("\n")
PY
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


if [ -d apps/automystics_crm ]; then
  ./env/bin/pip install -e apps/automystics_crm --quiet || ./env/bin/pip install -e apps/automystics_crm
  grep -qxF automystics_crm sites/apps.txt || echo automystics_crm >> sites/apps.txt
  if [ -d apps/automystics_crm/automystics_crm/public ]; then
    ln -sfn /home/frappe/frappe-bench/apps/automystics_crm/automystics_crm/public \
      "$ASSETS_ROOT/automystics_crm"
  fi
fi

sync_page_islands

exec "$@"
