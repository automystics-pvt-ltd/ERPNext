#!/usr/bin/env python3
"""Rebuild sites/assets/assets.json from on-disk hashed dist bundles."""
from __future__ import annotations

import glob
import json
import os
import re
from pathlib import Path

BENCH = Path("/home/frappe/frappe-bench")
ASSETS = BENCH / "assets"
OUT = ASSETS / "assets.json"

# Map logical bundle name -> glob of hashed files under apps/*/public/dist
APP_PUBLIC = {
    "frappe": BENCH / "apps/frappe/frappe/public",
    "erpnext": BENCH / "apps/erpnext/erpnext/public",
    "hrms": BENCH / "apps/hrms/hrms/public",
}

HASHED = re.compile(r"^(?P<name>.+)\.(?P<hash>[A-Za-z0-9_-]{6,})\.(?P<ext>js|css)$")


def logical_name(filename: str) -> str | None:
    m = HASHED.match(filename)
    if not m:
        return None
    return f"{m.group('name')}.{m.group('ext')}"


def collect() -> dict[str, str]:
    assets: dict[str, str] = {}
    # Prefer newest mtime when multiple hashes exist
    candidates: dict[str, tuple[float, str]] = {}

    for app, public in APP_PUBLIC.items():
        dist = public / "dist"
        if not dist.exists():
            continue
        for path in dist.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix not in {".js", ".css"}:
                continue
            if path.name.endswith(".map"):
                continue
            # skip source maps already
            key = logical_name(path.name)
            if not key:
                continue
            # URL under /assets/<app>/dist/...
            rel = path.relative_to(public)
            url = f"/assets/{app}/{rel.as_posix()}"
            mtime = path.stat().st_mtime
            prev = candidates.get(key)
            if prev is None or mtime >= prev[0]:
                candidates[key] = (mtime, url)

    for key, (_, url) in candidates.items():
        assets[key] = url

    # Page islands live under frappe public dist/page-island
    island_dir = APP_PUBLIC["frappe"] / "dist/page-island"
    if island_dir.exists():
        css_files = sorted(island_dir.glob("frappe.island.*.css"), key=lambda p: p.stat().st_mtime, reverse=True)
        css_url = f"/assets/frappe/dist/page-island/{css_files[0].name}" if css_files else None
        mapping = {
            "frappe.page.notifications.island.js": "frappe.page.notifications.island.*.js",
            "frappe.page.profile.island.js": "frappe.page.profile.island.*.js",
            "frappe.page.search.island.js": "frappe.page.search.island.*.js",
            "hrms.page.employee-profile.island.js": "hrms.page.employee-profile.island.*.js",
            "hrms.page.organizational-chart.island.js": "hrms.page.organizational-chart.island.*.js",
        }
        for key, pattern in mapping.items():
            files = sorted(island_dir.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
            if not files:
                continue
            assets[key] = f"/assets/frappe/dist/page-island/{files[0].name}"
            if css_url:
                assets[key.replace(".js", ".css")] = css_url

    # Custom concatenated bundles
    for name in ("india_payroll.bundle.js", "tax_regime_selector.bundle.js"):
        p = ASSETS / "js" / name
        if p.exists():
            assets[name] = f"/assets/js/{name}"

    # Merge any known good keys from app erp360 manifests (non-destructive)
    for manifest in [
        BENCH / "apps/hrms/.erp360/assets.json",
        BENCH / "apps/india_payroll/.erp360/assets.json",
    ]:
        if not manifest.exists():
            continue
        patch = json.loads(manifest.read_text())
        for k, v in patch.items():
            assets.setdefault(k, v)

    return assets


def main() -> None:
    assets = collect()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(assets, indent=1, sort_keys=True) + "\n")
    # Keep sites/assets symlink target consistent
    print(f"wrote {OUT} keys={len(assets)}")
    print("hrms.bundle.js", assets.get("hrms.bundle.js"))
    print("desk.bundle.js", assets.get("desk.bundle.js"))
    print("erpnext.bundle.js", assets.get("erpnext.bundle.js"))
    print("tax_regime_selector.bundle.js", assets.get("tax_regime_selector.bundle.js"))


if __name__ == "__main__":
    main()
