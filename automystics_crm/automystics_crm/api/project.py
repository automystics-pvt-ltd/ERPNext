# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Project APIs — create from SO; milestones & blockers for Desk/overview."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import date_diff, getdate, nowdate


@frappe.whitelist()
def create_from_sales_order(sales_order: str, project_template: str | None = None) -> dict:
	"""Idempotent Project create/link from a submitted Sales Order."""
	if not sales_order:
		frappe.throw(_("sales_order is required"))
	roles = set(frappe.get_roles())
	allowed = {
		"System Manager",
		"Projects Manager",
		"Project Director",
		"Delivery Manager",
		"Sales Manager",
		"CRM Admin",
		"Business Owner",
	}
	if not (roles & allowed) and frappe.session.user != "Administrator":
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	from automystics_crm.project_utils import create_project_from_sales_order

	name = create_project_from_sales_order(sales_order, project_template=project_template or None)
	return {"project": name, "sales_order": sales_order}


@frappe.whitelist()
def get_milestones_and_blockers(project: str) -> dict:
	"""Milestones + blocked/overdue open tasks for Project overview consumers."""
	if not project:
		frappe.throw(_("project is required"))
	if not frappe.has_permission("Project", "read", project):
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	today = getdate(nowdate())
	milestones = frappe.get_all(
		"Task",
		filters={"project": project, "is_milestone": 1, "status": ["!=", "Cancelled"]},
		fields=["name", "subject", "status", "exp_end_date", "is_milestone", "priority"],
		order_by="exp_end_date asc",
		limit_page_length=50,
	)
	for m in milestones:
		if m.exp_end_date:
			m["days_to_due"] = date_diff(getdate(m.exp_end_date), today)

	open_tasks = frappe.get_all(
		"Task",
		filters={
			"project": project,
			"status": ["not in", ["Completed", "Cancelled", "Template"]],
		},
		fields=["name", "subject", "status", "exp_end_date", "priority"],
		limit_page_length=200,
	)
	# Blocked = has incomplete depends_on
	blockers = []
	overdue = []
	for t in open_tasks:
		deps = frappe.get_all(
			"Task Depends On",
			filters={"parent": t.name, "parenttype": "Task"},
			fields=["task"],
		)
		blocking = []
		for d in deps:
			st = frappe.db.get_value("Task", d.task, "status")
			if st not in {"Completed", "Cancelled", "Template"}:
				blocking.append({"task": d.task, "status": st})
		if blocking:
			blockers.append({**t, "blocked_by": blocking})
		if t.exp_end_date and getdate(t.exp_end_date) < today:
			overdue.append({**t, "days_overdue": date_diff(today, getdate(t.exp_end_date))})

	return {
		"project": project,
		"milestones": milestones,
		"blockers": blockers,
		"overdue": overdue,
		"counts": {
			"milestones": len(milestones),
			"blockers": len(blockers),
			"overdue": len(overdue),
			"open_tasks": len(open_tasks),
		},
	}
