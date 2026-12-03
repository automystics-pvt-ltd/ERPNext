# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Project creation helpers from commercial documents (idempotent)."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import today


def create_project_from_sales_order(sales_order: str, project_template: str | None = None) -> str:
	"""Create or return existing Project linked to Sales Order. Idempotent."""
	if not sales_order:
		frappe.throw(_("Sales Order is required"))

	existing = frappe.db.get_value(
		"Project",
		{"sales_order": sales_order, "status": ["!=", "Cancelled"]},
		"name",
	)
	if existing:
		_ensure_so_project_link(sales_order, existing)
		return existing

	so = frappe.get_doc("Sales Order", sales_order)
	if so.docstatus != 1:
		frappe.throw(_("Sales Order must be submitted before creating a Project."))

	# Prefer SO.project if already set to a real Project
	if so.project and frappe.db.exists("Project", so.project):
		proj = frappe.get_doc("Project", so.project)
		if not proj.sales_order:
			proj.db_set("sales_order", sales_order, update_modified=False)
		_link_commercial(proj, so)
		return proj.name

	opp = _resolve_opportunity(so)
	contract = _resolve_contract(so, opp)

	project_name = f"{so.customer_name or so.customer} — {so.name}"
	doc = frappe.get_doc(
		{
			"doctype": "Project",
			"project_name": project_name[:140],
			"company": so.company,
			"customer": so.customer,
			"sales_order": so.name,
			"expected_start_date": today(),
			"status": "Open",
			"percent_complete_method": "Task Completion",
			"priority": "Medium",
		}
	)
	if project_template and frappe.db.exists("Project Template", project_template):
		doc.project_template = project_template
	if doc.meta.has_field("custom_opportunity") and opp:
		doc.custom_opportunity = opp
	if doc.meta.has_field("custom_contract") and contract:
		doc.custom_contract = contract
	if doc.meta.has_field("workflow_state") and frappe.db.exists("Workflow State", "Planning"):
		doc.workflow_state = "Planning"

	# Avoid re-entrancy with conversion guards when SO already points elsewhere
	frappe.flags.ignore_project_conversion_guard = False
	doc.insert(ignore_permissions=True)
	_ensure_so_project_link(so.name, doc.name)
	return doc.name


def _ensure_so_project_link(sales_order: str, project: str) -> None:
	current = frappe.db.get_value("Sales Order", sales_order, "project")
	if current != project:
		frappe.db.set_value("Sales Order", sales_order, "project", project, update_modified=False)


def _link_commercial(proj, so) -> None:
	opp = _resolve_opportunity(so)
	contract = _resolve_contract(so, opp)
	updates = {}
	if proj.meta.has_field("custom_opportunity") and opp and not proj.get("custom_opportunity"):
		updates["custom_opportunity"] = opp
	if proj.meta.has_field("custom_contract") and contract and not proj.get("custom_contract"):
		updates["custom_contract"] = contract
	for k, v in updates.items():
		proj.db_set(k, v, update_modified=False)


def _resolve_opportunity(so) -> str | None:
	"""Walk Quotation → Opportunity via Sales Order Item.prevdoc_docname."""
	for row in so.get("items") or []:
		prev = row.get("prevdoc_docname")
		if not prev:
			continue
		if frappe.db.exists("Quotation", prev):
			opp = frappe.db.get_value("Quotation", prev, "opportunity")
			if opp:
				return opp
		if frappe.db.exists("Opportunity", prev):
			return prev
	return None


def _resolve_contract(so, opportunity: str | None) -> str | None:
	if frappe.db.exists("Custom Field", {"dt": "Contract", "fieldname": "custom_linked_sales_order"}):
		name = frappe.db.get_value(
			"Contract",
			{"custom_linked_sales_order": so.name, "docstatus": 1},
			"name",
		)
		if name:
			return name
	if opportunity and frappe.db.exists(
		"Custom Field", {"dt": "Contract", "fieldname": "custom_linked_opportunity"}
	):
		return frappe.db.get_value(
			"Contract",
			{"custom_linked_opportunity": opportunity, "docstatus": 1},
			"name",
		)
	return None
