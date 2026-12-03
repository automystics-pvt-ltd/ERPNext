# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure Automystics HRMS Desk workspace so features are discoverable."""

from __future__ import annotations

import frappe

WORKSPACE_NAME = "Automystics HR"


def ensure_workspace() -> str:
	"""Create / refresh public workspace with shortcuts to onboarding & location features."""
	if not frappe.db.exists("DocType", "Workspace"):
		return ""

	# Only wipe HR workspaces — never Automystics CRM / Project Management.
	for name in frappe.get_all(
		"Workspace",
		filters=[["name", "in", [WORKSPACE_NAME, "Automystics HRMS", "Automystics HR Ops"]]],
		pluck="name",
	):
		frappe.delete_doc("Workspace", name, force=True, ignore_permissions=True)

	shortcuts = [
		{"label": "New Employee", "link_to": "Employee", "type": "DocType", "doc_view": "List"},
		{"label": "User", "link_to": "User", "type": "DocType", "doc_view": "List"},
		{"label": "Shift Assignment", "link_to": "Shift Assignment", "type": "DocType", "doc_view": "List"},
		{"label": "Employee Checkin", "link_to": "Employee Checkin", "type": "DocType", "doc_view": "List"},
		{"label": "Work Location (Geofence)", "link_to": "Authorised Work Location", "type": "DocType", "doc_view": "List"},
		{"label": "Location Consent", "link_to": "Employee Location Consent", "type": "DocType", "doc_view": "List"},
		{"label": "Login / Access History", "link_to": "Employee Login History", "type": "DocType", "doc_view": "List"},
		{"label": "Attendance Correction", "link_to": "Attendance Correction Request", "type": "DocType", "doc_view": "List"},
		{"label": "Company Policy", "link_to": "Company Policy", "type": "DocType", "doc_view": "List"},
		{"label": "ESS Portal", "url": "/ess", "type": "URL"},
		{"label": "HR Home", "url": "/hr-home", "type": "URL"},
		{"label": "Onboarding Help", "url": "/hr-help", "type": "URL"},
	]
	filtered = []
	for s in shortcuts:
		if s["type"] == "DocType" and not frappe.db.exists("DocType", s["link_to"]):
			continue
		filtered.append(s)

	content = [
		{"id": f"am{i:02d}", "type": "shortcut", "data": {"shortcut_name": s["label"], "col": 3}}
		for i, s in enumerate(filtered)
	]

	doc = frappe.get_doc(
		{
			"doctype": "Workspace",
			"label": WORKSPACE_NAME,
			"title": WORKSPACE_NAME,
			"public": 1,
			"is_hidden": 0,
			"module": "Automystics HRMS",
			"icon": "users",
			"sequence_id": 0.5,
			"content": frappe.as_json(content),
		}
	)
	if doc.meta.has_field("app"):
		doc.app = "automystics_hrms"

	for s in filtered:
		row = {"label": s["label"], "type": s["type"]}
		if s["type"] == "URL":
			row["url"] = s["url"]
		else:
			row["link_to"] = s["link_to"]
			row["doc_view"] = s.get("doc_view") or "List"
		doc.append("shortcuts", row)

	for card_label, doctypes in (
		(
			"Onboard Employee",
			["User", "Employee", "Shift Assignment", "Salary Structure Assignment", "Leave Allocation"],
		),
		(
			"Attendance & Location",
			[
				"Authorised Work Location",
				"Employee Location Consent",
				"Employee Checkin",
				"Attendance",
				"Attendance Correction Request",
				"Employee Login History",
			],
		),
		(
			"Policies & Access",
			[
				"Company Policy",
				"Policy Acknowledgement",
				"Approval Delegation",
				"HR Integration Registry",
				"Data Retention Policy",
				"Exit Clearance Checklist",
			],
		),
	):
		doc.append("links", {"label": card_label, "type": "Card Break", "hidden": 0})
		for dt in doctypes:
			if not frappe.db.exists("DocType", dt):
				continue
			doc.append(
				"links",
				{
					"label": dt,
					"link_type": "DocType",
					"link_to": dt,
					"type": "Link",
					"hidden": 0,
				},
			)

	if frappe.db.exists("Report", "Attendance Exceptions"):
		doc.append("links", {"label": "Reports", "type": "Card Break", "hidden": 0})
		doc.append(
			"links",
			{
				"label": "Attendance Exceptions",
				"link_type": "Report",
				"link_to": "Attendance Exceptions",
				"type": "Link",
				"is_query_report": 1,
				"hidden": 0,
			},
		)

	doc.insert(ignore_permissions=True)
	# Frappe 17 Workspace Sidebar archives are not editable via insert; shortcuts on Workspace are enough.
	frappe.clear_cache()
	return doc.name
