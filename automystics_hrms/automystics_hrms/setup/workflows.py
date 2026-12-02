# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent HR approval workflows (custom app — no core edits)."""

from __future__ import annotations

import frappe


def ensure_workflows() -> list[str]:
	_ensure_states()
	_ensure_actions()
	created = []
	# Payroll Entry workflow is opt-in: native HRMS submit UX often conflicts.
	# Enable with site_config automystics_enable_payroll_workflow=1.
	specs = [
		(
			"Leave Application Approval",
			"Leave Application",
			[
				("Pending", 0, "Employee"),
				("Approved", 1, "HR Manager"),
				("Rejected", 1, "HR Manager"),
			],
			[
				("Pending", "Approve", "Approved", "Reporting Manager"),
				("Pending", "Approve", "Approved", "HR Manager"),
				("Pending", "Approve", "Approved", "HR Admin"),
				("Pending", "Reject", "Rejected", "Reporting Manager"),
				("Pending", "Reject", "Rejected", "HR Manager"),
			],
		),
		(
			"Attendance Correction Approval",
			"Attendance Correction Request",
			[
				("Pending", 0, "Employee"),
				("Approved", 1, "HR Manager"),
				("Rejected", 1, "HR Manager"),
			],
			[
				("Pending", "Approve", "Approved", "Reporting Manager"),
				("Pending", "Approve", "Approved", "HR Manager"),
				("Pending", "Approve", "Approved", "HR Admin"),
				("Pending", "Reject", "Rejected", "HR Manager"),
			],
		),
		(
			"Expense Claim Approval",
			"Expense Claim",
			[
				("Pending", 0, "Employee"),
				("Approved", 1, "Finance Manager"),
				("Rejected", 1, "Finance Manager"),
			],
			[
				("Pending", "Approve", "Approved", "Reporting Manager"),
				("Pending", "Approve", "Approved", "Department Manager"),
				("Pending", "Approve", "Approved", "Finance Manager"),
				("Pending", "Reject", "Rejected", "Finance Manager"),
			],
		),
	]
	if frappe.conf.get("automystics_enable_payroll_workflow"):
		specs.append(
			(
				"Payroll Entry Approval",
				"Payroll Entry",
				[
					("Draft Review", 0, "Payroll Admin"),
					("Pending Finance", 0, "Payroll Admin"),
					("Approved", 1, "Finance Manager"),
					("Rejected", 0, "Finance Manager"),
				],
				[
					("Draft Review", "Submit", "Pending Finance", "Payroll Admin"),
					("Draft Review", "Submit", "Pending Finance", "HR Admin"),
					("Pending Finance", "Approve", "Approved", "Finance Manager"),
					("Pending Finance", "Approve", "Approved", "Accounts Manager"),
					("Pending Finance", "Reject", "Rejected", "Finance Manager"),
				],
			)
		)
	for name, doctype, states, transitions in specs:
		if _ensure_workflow(name, doctype, states, transitions):
			created.append(name)
	return created


def _ensure_states() -> None:
	for state, style in [
		("Pending", "Warning"),
		("Approved", "Success"),
		("Rejected", "Danger"),
		("Open", "Primary"),
		("Cancelled", "Danger"),
		("Draft Review", "Primary"),
		("Pending Finance", "Warning"),
	]:
		if frappe.db.exists("Workflow State", state):
			continue
		frappe.get_doc(
			{"doctype": "Workflow State", "workflow_state_name": state, "style": style}
		).insert(ignore_permissions=True)


def _ensure_actions() -> None:
	for action in ("Approve", "Reject", "Submit", "Cancel"):
		if frappe.db.exists("Workflow Action Master", action):
			continue
		frappe.get_doc(
			{"doctype": "Workflow Action Master", "workflow_action_name": action}
		).insert(ignore_permissions=True)


def _ensure_workflow_state_field(doctype: str) -> None:
	if frappe.get_meta(doctype).has_field("workflow_state"):
		return
	frappe.get_doc(
		{
			"doctype": "Custom Field",
			"dt": doctype,
			"fieldname": "workflow_state",
			"label": "Workflow State",
			"fieldtype": "Link",
			"options": "Workflow State",
			"hidden": 1,
			"allow_on_submit": 1,
			"no_copy": 1,
		}
	).insert(ignore_permissions=True)


def _ensure_workflow(
	name: str,
	doctype: str,
	states: list[tuple[str, int, str]],
	transitions: list[tuple[str, str, str, str]],
) -> bool:
	if frappe.db.exists("Workflow", name):
		# Keep active
		frappe.db.set_value("Workflow", name, "is_active", 1)
		return False
	_ensure_workflow_state_field(doctype)
	doc = frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": name,
			"document_type": doctype,
			"is_active": 1,
			"override_status": 0,
			"send_email_alert": 0,
			"workflow_state_field": "workflow_state",
		}
	)
	for state, docstatus, role in states:
		doc.append(
			"states",
			{
				"state": state,
				"doc_status": str(docstatus),
				"allow_edit": role,
				"is_optional_state": 0,
			},
		)
	for state, action, next_state, allowed in transitions:
		doc.append(
			"transitions",
			{
				"state": state,
				"action": action,
				"next_state": next_state,
				"allowed": allowed,
				"allow_self_approval": 0,
			},
		)
	doc.insert(ignore_permissions=True)
	return True
