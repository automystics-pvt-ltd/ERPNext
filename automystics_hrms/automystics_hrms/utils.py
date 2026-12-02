# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe


def check_app_permission() -> bool:
	"""Show Automystics HRMS on the apps screen for desk users with HR access."""
	if frappe.session.user == "Administrator":
		return True

	user_type = frappe.get_cached_value("User", frappe.session.user, "user_type")
	if user_type == "Website User":
		return False

	roles = set(frappe.get_roles())
	allowed = {
		"System Manager",
		"HR Manager",
		"HR User",
		"Super Admin",
		"HR Admin",
		"HR Executive",
		"Payroll Admin",
		"Finance Manager",
		"Department Manager",
		"Reporting Manager",
		"Employee",
	}
	if roles & allowed:
		return True

	return bool(frappe.has_permission("Employee", ptype="read"))
