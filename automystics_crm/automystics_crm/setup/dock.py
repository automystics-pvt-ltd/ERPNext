# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure Automystics CRM app Dock so CRM + Project Management are on the rail."""

from __future__ import annotations

import frappe

APP_NAME = "automystics_crm"


def ensure_dock() -> str | None:
	"""Create / refresh Dock for automystics_crm with CRM + PM workspaces.

	Standard Docks are app content (JSON under dock/). Writes require a system flag
	outside developer mode — set in_migrate for install/migrate callers.
	"""
	if not frappe.db.exists("DocType", "Dock"):
		return None

	items = []
	for title, workspace, icon in (
		("CRM", "Automystics CRM", "handshake-soft"),
		("Project Management", "Project Management", "gantt-chart-soft"),
	):
		if not frappe.db.exists("Workspace", workspace):
			continue
		items.append(
			{
				"link_type": "Workspace",
				"link_to": workspace,
				"icon": icon,
				"title": title,
				"hidden": 0,
			}
		)
	if not items:
		return None

	existing_names = frappe.get_all("Dock", filters={"app": APP_NAME}, pluck="name")
	prev_migrate = frappe.flags.get("in_migrate")
	frappe.flags.in_migrate = True
	try:
		if existing_names:
			doc = frappe.get_doc("Dock", existing_names[0])
			doc.items = []
			for row in items:
				doc.append("items", row)
			if doc.meta.has_field("standard"):
				doc.standard = 1
			doc.save(ignore_permissions=True)
			for extra in existing_names[1:]:
				frappe.delete_doc("Dock", extra, force=True, ignore_permissions=True)
			return doc.name

		doc = frappe.get_doc(
			{
				"doctype": "Dock",
				"name": APP_NAME,
				"app": APP_NAME,
				"standard": 1,
				"user": "",
				"items": items,
			}
		)
		doc.insert(ignore_permissions=True)
		return doc.name
	finally:
		frappe.flags.in_migrate = prev_migrate
