# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _

from automystics_hrms.setup.seed import run as seed_run


@frappe.whitelist()
def seed_demo_data() -> dict:
	"""Create company, org masters, sample employees, and HQ geofence (idempotent)."""
	if not frappe.has_permission("Employee", "create"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	return seed_run()
