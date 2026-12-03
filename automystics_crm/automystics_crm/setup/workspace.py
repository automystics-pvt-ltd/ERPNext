# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure Automystics CRM Desk workspace linking native CRM / Projects DocTypes."""

from __future__ import annotations

import frappe

WORKSPACE_NAME = "Automystics CRM"


def ensure_workspace() -> str:
	"""Create / refresh public workspace with shortcuts to native Lead-to-Project spine."""
	if not frappe.db.exists("DocType", "Workspace"):
		return ""

	for name in frappe.get_all(
		"Workspace",
		filters=[["name", "in", [WORKSPACE_NAME, "Automystics CRM Ops"]]],
		pluck="name",
	):
		frappe.delete_doc("Workspace", name, force=True, ignore_permissions=True)

	shortcuts = [
		{"label": "Lead", "link_to": "Lead", "type": "DocType", "doc_view": "List"},
		{"label": "Opportunity", "link_to": "Opportunity", "type": "DocType", "doc_view": "List"},
		{"label": "Sales Stage", "link_to": "Sales Stage", "type": "DocType", "doc_view": "List"},
		{"label": "Customer", "link_to": "Customer", "type": "DocType", "doc_view": "List"},
		{"label": "Contact", "link_to": "Contact", "type": "DocType", "doc_view": "List"},
		{"label": "Quotation", "link_to": "Quotation", "type": "DocType", "doc_view": "List"},
		{"label": "Sales Order", "link_to": "Sales Order", "type": "DocType", "doc_view": "List"},
		{"label": "Contract", "link_to": "Contract", "type": "DocType", "doc_view": "List"},
		{"label": "Campaign", "link_to": "Campaign", "type": "DocType", "doc_view": "List"},
		{"label": "Project", "link_to": "Project", "type": "DocType", "doc_view": "List"},
		{"label": "Task", "link_to": "Task", "type": "DocType", "doc_view": "List"},
		{"label": "Timesheet", "link_to": "Timesheet", "type": "DocType", "doc_view": "List"},
		{"label": "Resource Allocation", "link_to": "Resource Allocation", "type": "DocType", "doc_view": "List"},
		{"label": "Project Risk", "link_to": "Project Risk", "type": "DocType", "doc_view": "List"},
		{"label": "Project Change Request", "link_to": "Project Change Request", "type": "DocType", "doc_view": "List"},
		{"label": "Project Deliverable", "link_to": "Project Deliverable", "type": "DocType", "doc_view": "List"},
		{"label": "Issue", "link_to": "Issue", "type": "DocType", "doc_view": "List"},
		{"label": "Website Enquiry Form", "url": "/lead-enquiry", "type": "URL"},
		{"label": "Native CRM Workspace", "url": "/app/crm", "type": "URL"},
		{"label": "Native Projects Workspace", "url": "/app/projects", "type": "URL"},
	]
	filtered = []
	for s in shortcuts:
		if s["type"] == "DocType" and not frappe.db.exists("DocType", s["link_to"]):
			continue
		filtered.append(s)

	content = [
		{"id": f"crm{i:02d}", "type": "shortcut", "data": {"shortcut_name": s["label"], "col": 3}}
		for i, s in enumerate(filtered)
	]

	doc = frappe.get_doc(
		{
			"doctype": "Workspace",
			"label": WORKSPACE_NAME,
			"title": WORKSPACE_NAME,
			"public": 1,
			"is_hidden": 0,
			"module": "Automystics CRM",
			"icon": "handshake",
			"sequence_id": 0.4,
			"content": frappe.as_json(content),
		}
	)
	if doc.meta.has_field("app"):
		doc.app = "automystics_crm"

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
			"CRM & Pipeline",
			["Lead", "Opportunity", "Prospect", "Campaign", "Customer", "Contact", "Address", "Communication"],
		),
		(
			"Customer 360",
			["Customer", "Opportunity", "Quotation", "Sales Order", "Project", "Sales Invoice", "Issue", "Contract"],
		),
		(
			"Commercial",
			["Quotation", "Sales Order", "Contract", "Sales Invoice", "Payment Entry"],
		),
		(
			"Projects & Delivery",
			[
				"Project",
				"Task",
				"Timesheet",
				"Resource Allocation",
				"Project Template",
				"Project Deliverable",
				"Project Risk",
				"Project Change Request",
				"Project Update",
				"Issue",
			],
		),
		(
			"Buying for Projects",
			["Material Request", "Purchase Order", "Supplier"],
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

	report_names = [
		"Lead Details",
		"Sales Pipeline Analytics",
		"Opportunity Summary by Sales Stage",
		"Project Summary",
		"Delayed Tasks Summary",
		"Timesheet Billing Summary",
		"Accounts Receivable",
		"Resource Utilization",
		"Delivery Performance",
		"Campaign ROI",
	]
	existing_reports = [r for r in report_names if frappe.db.exists("Report", r)]
	if existing_reports:
		doc.append("links", {"label": "Key Reports", "type": "Card Break", "hidden": 0})
		for report in existing_reports:
			doc.append(
				"links",
				{
					"label": report,
					"link_type": "Report",
					"link_to": report,
					"type": "Link",
					"is_query_report": 1,
					"hidden": 0,
				},
			)

	doc.insert(ignore_permissions=True)
	frappe.clear_cache()
	return doc.name
