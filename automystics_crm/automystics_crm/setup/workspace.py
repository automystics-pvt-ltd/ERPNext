# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Ensure Automystics CRM + Project Management Desk workspaces."""

from __future__ import annotations

import frappe

CRM_WORKSPACE = "Automystics CRM"
PM_WORKSPACE = "Project Management"

# Only wipe our CRM/PM workspaces — never Automystics HR / other apps.
_OWNED_WORKSPACES = (
	CRM_WORKSPACE,
	PM_WORKSPACE,
	"Automystics CRM Ops",
	"Automystics Projects",
)


def ensure_workspace() -> str:
	"""Create / refresh CRM and Project Management workspaces. Returns PM workspace name."""
	if not frappe.db.exists("DocType", "Workspace"):
		return ""

	_delete_owned_workspaces()
	ensure_crm_workspace()
	pm_name = ensure_pm_workspace()
	try:
		from automystics_crm.setup.dock import ensure_dock

		ensure_dock()
	except Exception:
		frappe.log_error(title="automystics_crm ensure_dock failed")
	return pm_name


def ensure_crm_workspace() -> str:
	"""Public CRM workspace (commercial + pipeline spine)."""
	shortcuts = _filter_shortcuts(
		[
			{"label": "Lead", "link_to": "Lead", "type": "DocType", "doc_view": "List"},
			{"label": "Opportunity", "link_to": "Opportunity", "type": "DocType", "doc_view": "List"},
			{"label": "Sales Stage", "link_to": "Sales Stage", "type": "DocType", "doc_view": "List"},
			{"label": "Customer", "link_to": "Customer", "type": "DocType", "doc_view": "List"},
			{"label": "Contact", "link_to": "Contact", "type": "DocType", "doc_view": "List"},
			{"label": "Quotation", "link_to": "Quotation", "type": "DocType", "doc_view": "List"},
			{"label": "Sales Order", "link_to": "Sales Order", "type": "DocType", "doc_view": "List"},
			{"label": "Proforma Invoice", "link_to": "Proforma Invoice", "type": "DocType", "doc_view": "List"},
			{"label": "Sales Invoice", "link_to": "Sales Invoice", "type": "DocType", "doc_view": "List"},
			{"label": "Payment Entry", "link_to": "Payment Entry", "type": "DocType", "doc_view": "List"},
			{"label": "Contract", "link_to": "Contract", "type": "DocType", "doc_view": "List"},
			{"label": "Campaign", "link_to": "Campaign", "type": "DocType", "doc_view": "List"},
			{"label": "Project Management", "url": "/desk/project-management", "type": "URL"},
			{"label": "Website Enquiry Form", "url": "/lead-enquiry", "type": "URL"},
			{"label": "Native CRM Workspace", "url": "/app/crm", "type": "URL"},
		]
	)
	cards = (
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
			"Billing & Receivables",
			["Proforma Invoice", "Sales Invoice", "Payment Entry", "Payment Terms Template", "Mode of Payment"],
		),
		(
			"Handoff to Delivery",
			["Sales Order", "Project", "Project Template"],
		),
	)
	reports = [
		"Lead Details",
		"Sales Pipeline Analytics",
		"Opportunity Summary by Sales Stage",
		"Accounts Receivable",
		"Customer Account Statement",
		"Customer Ledger Summary",
		"Campaign ROI",
	]
	return _insert_workspace(
		label=CRM_WORKSPACE,
		icon="handshake",
		sequence_id=0.4,
		shortcuts=shortcuts,
		cards=cards,
		reports=reports,
		content_prefix="crm",
	)


def ensure_pm_workspace() -> str:
	"""Dedicated Project Management workspace (delivery / ops spine)."""
	shortcuts = _filter_shortcuts(
		[
			{"label": "Project", "link_to": "Project", "type": "DocType", "doc_view": "List"},
			{"label": "Task", "link_to": "Task", "type": "DocType", "doc_view": "List"},
			{"label": "Timesheet", "link_to": "Timesheet", "type": "DocType", "doc_view": "List"},
			{"label": "Resource Allocation", "link_to": "Resource Allocation", "type": "DocType", "doc_view": "List"},
			{"label": "Project Template", "link_to": "Project Template", "type": "DocType", "doc_view": "List"},
			{"label": "Project Deliverable", "link_to": "Project Deliverable", "type": "DocType", "doc_view": "List"},
			{"label": "Project Risk", "link_to": "Project Risk", "type": "DocType", "doc_view": "List"},
			{"label": "Project Change Request", "link_to": "Project Change Request", "type": "DocType", "doc_view": "List"},
			{"label": "Project Update", "link_to": "Project Update", "type": "DocType", "doc_view": "List"},
			{"label": "Issue", "link_to": "Issue", "type": "DocType", "doc_view": "List"},
			{"label": "Material Request", "link_to": "Material Request", "type": "DocType", "doc_view": "List"},
			{"label": "Purchase Order", "link_to": "Purchase Order", "type": "DocType", "doc_view": "List"},
			{"label": "Automystics CRM", "url": "/desk/automystics-crm", "type": "URL"},
			{"label": "Native Projects Workspace", "url": "/app/projects", "type": "URL"},
		]
	)
	cards = (
		(
			"Delivery spine",
			[
				"Project",
				"Task",
				"Timesheet",
				"Resource Allocation",
				"Project Template",
				"Project Update",
			],
		),
		(
			"Governance",
			["Project Deliverable", "Project Risk", "Project Change Request", "Issue"],
		),
		(
			"Procurement",
			["Material Request", "Purchase Order", "Supplier"],
		),
		(
			"Commercial handoff",
			["Sales Order", "Customer", "Quotation"],
		),
	)
	reports = [
		"Project Summary",
		"Delayed Tasks Summary",
		"Timesheet Billing Summary",
		"Resource Utilization",
		"Delivery Performance",
	]
	return _insert_workspace(
		label=PM_WORKSPACE,
		icon="project",
		sequence_id=0.45,
		shortcuts=shortcuts,
		cards=cards,
		reports=reports,
		content_prefix="pm",
	)


def _delete_owned_workspaces() -> None:
	for name in frappe.get_all(
		"Workspace",
		filters=[["name", "in", list(_OWNED_WORKSPACES)]],
		pluck="name",
	):
		frappe.delete_doc("Workspace", name, force=True, ignore_permissions=True)


def _filter_shortcuts(shortcuts: list[dict]) -> list[dict]:
	filtered: list[dict] = []
	for s in shortcuts:
		if s["type"] == "DocType" and not frappe.db.exists("DocType", s["link_to"]):
			continue
		filtered.append(s)
	return filtered


def _insert_workspace(
	*,
	label: str,
	icon: str,
	sequence_id: float,
	shortcuts: list[dict],
	cards: tuple[tuple[str, list[str]], ...],
	reports: list[str],
	content_prefix: str,
) -> str:
	content = [
		{
			"id": f"{content_prefix}{i:02d}",
			"type": "shortcut",
			"data": {"shortcut_name": s["label"], "col": 3},
		}
		for i, s in enumerate(shortcuts)
	]

	doc = frappe.get_doc(
		{
			"doctype": "Workspace",
			"label": label,
			"title": label,
			"public": 1,
			"is_hidden": 0,
			"module": "Automystics CRM",
			"icon": icon,
			"sequence_id": sequence_id,
			"content": frappe.as_json(content),
		}
	)
	if doc.meta.has_field("app"):
		doc.app = "automystics_crm"

	for s in shortcuts:
		row = {"label": s["label"], "type": s["type"]}
		if s["type"] == "URL":
			row["url"] = s["url"]
		else:
			row["link_to"] = s["link_to"]
			row["doc_view"] = s.get("doc_view") or "List"
		doc.append("shortcuts", row)

	for card_label, doctypes in cards:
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

	existing_reports = [r for r in reports if frappe.db.exists("Report", r)]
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
