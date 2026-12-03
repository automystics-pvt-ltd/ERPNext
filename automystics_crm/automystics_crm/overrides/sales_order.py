# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Sales Order → Project automation (idempotent)."""

from __future__ import annotations

import frappe


def on_submit(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	if getattr(frappe.flags, "skip_project_from_so", False):
		return
	# Opt-out per order via custom check if present
	if doc.meta.has_field("custom_skip_auto_project") and doc.get("custom_skip_auto_project"):
		return
	from automystics_crm.project_utils import create_project_from_sales_order

	template = None
	if doc.meta.has_field("custom_project_template") and doc.get("custom_project_template"):
		template = doc.custom_project_template
	try:
		create_project_from_sales_order(doc.name, project_template=template)
	except Exception:
		frappe.log_error(title="Automystics: Project from Sales Order failed", message=frappe.get_traceback())
		raise
