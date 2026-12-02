# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure app public/ assets (logos, css, js) are linked into sites/assets.

Pilot prebuilt installs often leave only ``dist/`` under ``sites/assets/<app>``,
so ``/assets/<app>/images/*`` 404s. This helper moves any orphaned ``dist`` into
the app ``public/`` tree and symlinks ``public`` → ``sites/assets/<app>``.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import frappe


def ensure_asset_links(apps: list[str] | None = None) -> list[str]:
	"""Link each installed app's ``public`` folder into ``sites/assets``.

	Returns the list of apps that were linked or refreshed.
	"""
	sites_path = Path(frappe.get_site_path()).parent  # .../sites
	assets_path = sites_path / "assets"
	assets_path.mkdir(parents=True, exist_ok=True)
	(assets_path / "js").mkdir(exist_ok=True)
	(assets_path / "css").mkdir(exist_ok=True)

	linked: list[str] = []
	for app in apps or frappe.get_installed_apps():
		try:
			app_public = Path(frappe.get_app_path(app, "public"))
		except Exception:
			continue
		if not app_public.is_dir():
			continue

		target = assets_path / app
		# If target is a real directory holding only a prebuilt dist, salvage it.
		if target.exists() and not target.is_symlink():
			dist = target / "dist"
			if dist.is_dir() and not (app_public / "dist").exists():
				shutil.move(str(dist), str(app_public / "dist"))
			# Replace the incomplete assets dir with a public symlink.
			shutil.rmtree(target)

		if target.is_symlink() or target.exists():
			if target.is_symlink() and os.path.realpath(target) == os.path.realpath(app_public):
				linked.append(app)
				continue
			if target.is_symlink():
				target.unlink()
			elif target.exists():
				shutil.rmtree(target)

		os.symlink(app_public, target)
		linked.append(app)

	return linked


def ensure_website_branding() -> None:
	"""Point Website Settings at Automystics logo/favicon when unset."""
	logo = "/assets/automystics_hrms/images/automystics-logo.svg"
	favicon = "/assets/automystics_hrms/images/automystics-favicon.svg"
	ws = frappe.get_single("Website Settings")
	changed = False
	if not ws.app_logo:
		ws.app_logo = logo
		changed = True
	if not ws.favicon:
		ws.favicon = favicon
		changed = True
	if not ws.splash_image:
		ws.splash_image = logo
		changed = True
	if getattr(ws, "app_name", None) in (None, "", "Frappe"):
		ws.app_name = "Automystics HRMS"
		changed = True
	if changed:
		ws.flags.ignore_permissions = True
		ws.save()
