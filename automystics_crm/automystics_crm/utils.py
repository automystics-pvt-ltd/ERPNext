# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe


def check_app_permission() -> bool:
	"""Show Automystics CRM on the apps screen for desk users with CRM/PM access."""
	if frappe.session.user == "Administrator":
		return True

	user_type = frappe.get_cached_value("User", frappe.session.user, "user_type")
	if user_type == "Website User":
		return False

	roles = set(frappe.get_roles())
	allowed = {
		"System Manager",
		"Super Admin",
		"CRM Admin",
		"Sales Manager",
		"Sales User",
		"Sales Master Manager",
		"Marketing Manager",
		"Business Development Executive",
		"Project Director",
		"Projects Manager",
		"Projects User",
		"Delivery Manager",
		"Resource Manager",
		"Finance Manager",
		"Accounts Manager",
		"Accounts User",
		"Support Manager",
		"Support Team",
	}
	if roles & allowed:
		return True

	return bool(
		frappe.has_permission("Lead", ptype="read")
		or frappe.has_permission("Project", ptype="read")
		or frappe.has_permission("Opportunity", ptype="read")
	)
