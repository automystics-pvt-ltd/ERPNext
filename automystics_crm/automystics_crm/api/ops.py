# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _


@frappe.whitelist()
def get_ops_status() -> dict:
	"""Lightweight health snapshot for CRM/PM ops (permission-gated)."""
	roles = set(frappe.get_roles())
	allowed = {
		"System Manager",
		"Super Admin",
		"CRM Admin",
		"Business Owner",
		"Company Admin",
		"Project Director",
		"Sales Manager",
		"Projects Manager",
		"Finance Manager",
	}
	if not (roles & allowed) and frappe.session.user != "Administrator":
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	def _count(dt: str) -> int:
		return frappe.db.count(dt) if frappe.db.exists("DocType", dt) else 0

	from automystics_crm import __version__

	return {
		"app": "automystics_crm",
		"version": __version__,
		"site": frappe.local.site,
		"counts": {
			"Lead": _count("Lead"),
			"Opportunity": _count("Opportunity"),
			"Customer": _count("Customer"),
			"Quotation": _count("Quotation"),
			"Sales Order": _count("Sales Order"),
			"Project": _count("Project"),
			"Task": _count("Task"),
			"Timesheet": _count("Timesheet"),
			"Issue": _count("Issue"),
			"Campaign": _count("Campaign"),
			"Contract": _count("Contract"),
		},
		"optional_apps": {
			"crm": "crm" in frappe.get_installed_apps(),
			"helpdesk": "helpdesk" in frappe.get_installed_apps(),
			"automystics_hrms": "automystics_hrms" in frappe.get_installed_apps(),
		},
		"workspace": bool(frappe.db.exists("Workspace", "Automystics CRM")),
	}
