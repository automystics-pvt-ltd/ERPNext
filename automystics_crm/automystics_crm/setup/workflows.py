# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Quotation + Contract approval workflows (idempotent, no core forks)."""

from __future__ import annotations

import frappe

from automystics_crm.constants import QUOTATION_DISCOUNT_THRESHOLD_PCT

# Workflow document names (stable)
QUOTATION_WORKFLOW = "Automystics Quotation Approval"
CONTRACT_WORKFLOW = "Automystics Contract Approval"
PROJECT_WORKFLOW = "Automystics Project Lifecycle"


def ensure_workflows() -> list[str]:
	_ensure_states()
	_ensure_actions()
	_ensure_finance_role()
	created: list[str] = []
	if _ensure_quotation_workflow():
		created.append(QUOTATION_WORKFLOW)
	if _ensure_contract_workflow():
		created.append(CONTRACT_WORKFLOW)
	if _ensure_project_workflow():
		created.append(PROJECT_WORKFLOW)
	return created


def _ensure_finance_role() -> None:
	"""ERPNext often ships Accounts Manager but not Finance Manager — seed for matrix."""
	if frappe.db.exists("Role", "Finance Manager"):
		return
	frappe.get_doc(
		{
			"doctype": "Role",
			"role_name": "Finance Manager",
			"desk_access": 1,
			"is_custom": 1,
		}
	).insert(ignore_permissions=True)


def _ensure_states() -> None:
	for state, style in [
		("Draft", "Primary"),
		("Pending Approval", "Warning"),
		("Pending Finance Approval", "Warning"),
		("Approved", "Success"),
		("Rejected", "Danger"),
		("Active", "Success"),
		("Planning", "Primary"),
		("On Hold", "Warning"),
		("Completed", "Success"),
		("Closed", "Success"),
		("Cancelled", "Danger"),
	]:
		if frappe.db.exists("Workflow State", state):
			continue
		frappe.get_doc(
			{"doctype": "Workflow State", "workflow_state_name": state, "style": style}
		).insert(ignore_permissions=True)


def _ensure_actions() -> None:
	for action in (
		"Submit for Approval",
		"Approve",
		"Reject",
		"Request Finance",
		"Amend",
		"Activate",
		"Hold",
		"Resume",
		"Complete",
		"Close",
		"Cancel",
	):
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


def _ensure_quotation_workflow() -> bool:
	if not frappe.db.exists("DocType", "Quotation"):
		return False
	threshold = float(QUOTATION_DISCOUNT_THRESHOLD_PCT)
	# Discount below threshold → Sales Manager may Approve; at/above → route via Finance.
	low_disc = f"flt(doc.additional_discount_percentage or 0) < {threshold}"
	high_disc = f"flt(doc.additional_discount_percentage or 0) >= {threshold}"

	states = [
		("Draft", 0, "Sales User"),
		("Pending Approval", 0, "Sales User"),
		("Pending Finance Approval", 0, "Sales User"),
		("Approved", 1, "Sales Manager"),
		("Rejected", 0, "Sales User"),
	]
	transitions = [
		("Draft", "Submit for Approval", "Pending Approval", "Sales User", None),
		("Draft", "Submit for Approval", "Pending Approval", "Sales Manager", None),
		("Pending Approval", "Approve", "Approved", "Sales Manager", low_disc),
		("Pending Approval", "Request Finance", "Pending Finance Approval", "Sales Manager", high_disc),
		("Pending Approval", "Approve", "Approved", "Finance Manager", high_disc),
		("Pending Approval", "Approve", "Approved", "Accounts Manager", high_disc),
		("Pending Approval", "Reject", "Rejected", "Sales Manager", None),
		("Pending Approval", "Reject", "Rejected", "Finance Manager", None),
		("Pending Finance Approval", "Approve", "Approved", "Finance Manager", None),
		("Pending Finance Approval", "Approve", "Approved", "Accounts Manager", None),
		("Pending Finance Approval", "Reject", "Rejected", "Finance Manager", None),
		("Pending Finance Approval", "Reject", "Rejected", "Accounts Manager", None),
		("Rejected", "Amend", "Draft", "Sales User", None),
		("Rejected", "Amend", "Draft", "Sales Manager", None),
	]
	return _ensure_workflow(QUOTATION_WORKFLOW, "Quotation", states, transitions)


def _ensure_contract_workflow() -> bool:
	if not frappe.db.exists("DocType", "Contract"):
		return False
	states = [
		("Draft", 0, "Sales User"),
		("Pending Approval", 0, "Sales User"),
		("Approved", 1, "Sales Manager"),
		("Rejected", 0, "Sales User"),
	]
	transitions = [
		("Draft", "Submit for Approval", "Pending Approval", "Sales User", None),
		("Draft", "Submit for Approval", "Pending Approval", "Sales Manager", None),
		("Pending Approval", "Approve", "Approved", "Sales Manager", None),
		("Pending Approval", "Approve", "Approved", "Finance Manager", None),
		("Pending Approval", "Approve", "Approved", "Accounts Manager", None),
		("Pending Approval", "Reject", "Rejected", "Sales Manager", None),
		("Pending Approval", "Reject", "Rejected", "Finance Manager", None),
		("Rejected", "Amend", "Draft", "Sales User", None),
		("Rejected", "Amend", "Draft", "Sales Manager", None),
	]
	return _ensure_workflow(CONTRACT_WORKFLOW, "Contract", states, transitions)


def _ensure_project_workflow() -> bool:
	"""Project is not submittable — all states stay at docstatus 0; status synced in override."""
	if not frappe.db.exists("DocType", "Project"):
		return False
	states = [
		("Planning", 0, "Projects User"),
		("Active", 0, "Projects User"),
		("On Hold", 0, "Projects Manager"),
		("Completed", 0, "Projects Manager"),
		("Closed", 0, "Project Director"),
		("Cancelled", 0, "Projects Manager"),
	]
	# Project Director may be custom; also allow Projects Manager for Close as fallback
	transitions = [
		("Planning", "Activate", "Active", "Projects Manager", None),
		("Planning", "Activate", "Active", "Delivery Manager", None),
		("Planning", "Activate", "Active", "Project Director", None),
		("Planning", "Cancel", "Cancelled", "Projects Manager", None),
		("Active", "Hold", "On Hold", "Projects Manager", None),
		("Active", "Complete", "Completed", "Projects Manager", None),
		("Active", "Complete", "Completed", "Delivery Manager", None),
		("Active", "Cancel", "Cancelled", "Projects Manager", None),
		("On Hold", "Resume", "Active", "Projects Manager", None),
		("On Hold", "Cancel", "Cancelled", "Projects Manager", None),
		("Completed", "Close", "Closed", "Project Director", None),
		("Completed", "Close", "Closed", "Projects Manager", None),
	]
	return _ensure_workflow(PROJECT_WORKFLOW, "Project", states, transitions)


def _ensure_workflow(
	name: str,
	doctype: str,
	states: list[tuple],
	transitions: list[tuple],
) -> bool:
	"""Create workflow once. If it already exists, keep active and refresh conditions lightly."""
	if frappe.db.exists("Workflow", name):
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
	for row in transitions:
		state, action, next_state, allowed, condition = row
		payload = {
			"state": state,
			"action": action,
			"next_state": next_state,
			"allowed": allowed,
			"allow_self_approval": 0,
		}
		if condition:
			payload["condition"] = condition
		doc.append("transitions", payload)
	doc.insert(ignore_permissions=True)
	return True
