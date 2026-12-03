# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Customer portal-safe project summary (no cost/margin fields)."""

from __future__ import annotations

import frappe
from frappe import _


@frappe.whitelist()
def get_my_projects() -> list[dict]:
	"""List projects for the signed-in customer's portal user."""
	customers = _portal_customers()
	if not customers:
		return []
	rows = frappe.get_all(
		"Project",
		filters={"customer": ["in", customers], "status": ["!=", "Cancelled"]},
		fields=["name", "project_name", "status", "percent_complete", "expected_end_date"],
		order_by="modified desc",
		limit_page_length=100,
	)
	return rows


@frappe.whitelist()
def get_project_portal_view(project: str) -> dict:
	"""Safe project payload for customer portal — strips cost fields."""
	if not project:
		frappe.throw(_("project is required"))
	customers = _portal_customers()
	cust = frappe.db.get_value("Project", project, "customer")
	if not cust or cust not in customers:
		if "System Manager" not in frappe.get_roles() and frappe.session.user != "Administrator":
			frappe.throw(_("Not permitted"), frappe.PermissionError)

	proj = frappe.get_doc("Project", project)
	milestones = frappe.get_all(
		"Task",
		filters={"project": project, "is_milestone": 1, "status": ["!=", "Cancelled"]},
		fields=["name", "subject", "status", "exp_end_date"],
		order_by="exp_end_date asc",
	)
	deliverables = []
	if frappe.db.exists("DocType", "Project Deliverable"):
		deliverables = frappe.get_all(
			"Project Deliverable",
			filters={"project": project},
			fields=["name", "title", "status", "due_date", "customer_accepted"],
		)
	issues = frappe.get_all(
		"Issue",
		filters={"project": project},
		fields=["name", "subject", "status", "priority"],
		limit_page_length=50,
	)
	quotations = frappe.get_all(
		"Quotation",
		filters={"party_name": cust, "docstatus": 1},
		fields=["name", "grand_total", "status", "transaction_date"],
		limit_page_length=20,
	) if cust else []

	return {
		"project": {
			"name": proj.name,
			"project_name": proj.project_name,
			"status": proj.status,
			"percent_complete": proj.percent_complete,
			"expected_end_date": proj.expected_end_date,
		},
		"milestones": milestones,
		"deliverables": deliverables,
		"issues": issues,
		"quotations": quotations,
		# Explicitly omit: costing, margins, internal notes, budget
	}


def _portal_customers() -> list[str]:
	user = frappe.session.user
	if user in ("Guest", "Administrator"):
		if user == "Administrator":
			return frappe.get_all("Customer", pluck="name", limit_page_length=50)
		return []
	# Contact → Dynamic Link Customer
	contacts = frappe.get_all("Contact", filters={"user": user}, pluck="name")
	customers = set()
	for c in contacts:
		for link in frappe.get_all(
			"Dynamic Link",
			filters={"parenttype": "Contact", "parent": c, "link_doctype": "Customer"},
			fields=["link_name"],
		):
			customers.add(link.link_name)
	# Also User Permission
	for row in frappe.get_all(
		"User Permission",
		filters={"user": user, "allow": "Customer"},
		fields=["for_value"],
	):
		customers.add(row.for_value)
	return sorted(customers)
