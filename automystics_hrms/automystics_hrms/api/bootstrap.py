# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _

from automystics_hrms.setup.seed import run as seed_run


def _demo_seed_allowed() -> bool:
	"""Demo seeding is off in production unless explicitly enabled."""
	if frappe.conf.get("allow_automystics_demo_seed"):
		return True
	# Never allow on sites that look like production hostnames unless flag set.
	site = getattr(frappe.local, "site", "") or ""
	if site.endswith((".tech", ".com", ".in")) and "localhost" not in site and "staging" not in site:
		return False
	return bool(frappe.conf.get("developer_mode"))


@frappe.whitelist()
def ensure_site_masters() -> dict:
	"""Ensure Holiday List, Leave Period/Allocations, Shift and Salary masters.

	Safe for production. Requires System Manager / HR Admin / Super Admin.
	"""
	roles = set(frappe.get_roles())
	if not roles.intersection({"System Manager", "HR Admin", "Payroll Admin", "Super Admin"}):
		frappe.throw(_("Only HR/System managers may ensure site masters."), frappe.PermissionError)
	from automystics_hrms.setup.site_masters import ensure_site_masters as _ensure

	return _ensure()


@frappe.whitelist()
def seed_demo_data() -> dict:
	"""Create company, org masters, sample employees, and HQ geofence (idempotent).

	Requires System Manager (or Super Admin) and an explicit site config allow-list /
	developer_mode. Disabled by default on production hostnames.
	"""
	roles = set(frappe.get_roles())
	if not roles.intersection({"System Manager", "Super Admin"}):
		frappe.throw(_("Only System Manager or Super Admin may seed demo data."), frappe.PermissionError)
	if not _demo_seed_allowed():
		frappe.throw(
			_(
				"Demo seed is disabled. Set site_config allow_automystics_demo_seed=1 "
				"on a non-production site, or enable developer_mode."
			),
			frappe.PermissionError,
		)
	if not frappe.has_permission("Employee", "create"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	return seed_run()
