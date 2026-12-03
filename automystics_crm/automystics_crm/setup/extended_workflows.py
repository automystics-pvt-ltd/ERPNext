# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Timesheet, Resource Allocation, Project Change Request workflows."""

from __future__ import annotations

import frappe

from automystics_crm.setup.workflows import (
	_ensure_actions,
	_ensure_finance_role,
	_ensure_states,
	_ensure_workflow,
)

TIMESHEET_WORKFLOW = "Automystics Timesheet Approval"
ALLOCATION_WORKFLOW = "Automystics Resource Allocation Approval"
CHANGE_WORKFLOW = "Automystics Project Change Approval"


def ensure_extended_workflows() -> list[str]:
	_ensure_states()
	_ensure_actions()
	_ensure_finance_role()
	# Extra states/actions for change implement
	for state, style in [("Implemented", "Success"), ("Pending Review", "Warning")]:
		if not frappe.db.exists("Workflow State", state):
			frappe.get_doc(
				{"doctype": "Workflow State", "workflow_state_name": state, "style": style}
			).insert(ignore_permissions=True)
	if not frappe.db.exists("Workflow Action Master", "Implement"):
		frappe.get_doc(
			{"doctype": "Workflow Action Master", "workflow_action_name": "Implement"}
		).insert(ignore_permissions=True)

	created = []
	if _ensure_timesheet_workflow():
		created.append(TIMESHEET_WORKFLOW)
	if _ensure_allocation_workflow():
		created.append(ALLOCATION_WORKFLOW)
	if _ensure_change_workflow():
		created.append(CHANGE_WORKFLOW)
	return created


def _ensure_timesheet_workflow() -> bool:
	if not frappe.db.exists("DocType", "Timesheet"):
		return False
	states = [
		("Draft", 0, "Employee"),
		("Pending Approval", 0, "Employee"),
		("Approved", 1, "Projects Manager"),
		("Rejected", 0, "Employee"),
	]
	transitions = [
		("Draft", "Submit for Approval", "Pending Approval", "Employee", None),
		("Draft", "Submit for Approval", "Pending Approval", "Projects User", None),
		("Pending Approval", "Approve", "Approved", "Projects Manager", None),
		("Pending Approval", "Approve", "Approved", "Project Director", None),
		("Pending Approval", "Reject", "Rejected", "Projects Manager", None),
		("Rejected", "Amend", "Draft", "Employee", None),
		("Rejected", "Amend", "Draft", "Projects User", None),
	]
	return _ensure_workflow(TIMESHEET_WORKFLOW, "Timesheet", states, transitions)


def _ensure_allocation_workflow() -> bool:
	if not frappe.db.exists("DocType", "Resource Allocation"):
		return False
	states = [
		("Draft", 0, "Resource Manager"),
		("Pending Approval", 0, "Resource Manager"),
		("Approved", 1, "Projects Manager"),
		("Rejected", 0, "Resource Manager"),
	]
	transitions = [
		("Draft", "Submit for Approval", "Pending Approval", "Resource Manager", None),
		("Draft", "Submit for Approval", "Pending Approval", "Projects Manager", None),
		("Pending Approval", "Approve", "Approved", "Projects Manager", None),
		("Pending Approval", "Approve", "Approved", "Project Director", None),
		("Pending Approval", "Reject", "Rejected", "Projects Manager", None),
		("Rejected", "Amend", "Draft", "Resource Manager", None),
	]
	return _ensure_workflow(ALLOCATION_WORKFLOW, "Resource Allocation", states, transitions)


def _ensure_change_workflow() -> bool:
	if not frappe.db.exists("DocType", "Project Change Request"):
		return False
	# Cost impact > 0 requires Finance Manager approve path
	high_cost = "flt(doc.cost_impact or 0) > 0"
	zero_cost = "flt(doc.cost_impact or 0) <= 0"
	states = [
		("Draft", 0, "Projects User"),
		("Pending Approval", 0, "Projects User"),
		("Pending Finance Approval", 0, "Projects User"),
		("Approved", 1, "Projects Manager"),
		("Rejected", 0, "Projects User"),
	]
	transitions = [
		("Draft", "Submit for Approval", "Pending Approval", "Projects User", None),
		("Draft", "Submit for Approval", "Pending Approval", "Projects Manager", None),
		("Pending Approval", "Approve", "Approved", "Projects Manager", zero_cost),
		("Pending Approval", "Request Finance", "Pending Finance Approval", "Projects Manager", high_cost),
		("Pending Approval", "Approve", "Approved", "Finance Manager", high_cost),
		("Pending Approval", "Approve", "Approved", "Accounts Manager", high_cost),
		("Pending Approval", "Reject", "Rejected", "Projects Manager", None),
		("Pending Finance Approval", "Approve", "Approved", "Finance Manager", None),
		("Pending Finance Approval", "Approve", "Approved", "Accounts Manager", None),
		("Pending Finance Approval", "Reject", "Rejected", "Finance Manager", None),
		("Rejected", "Amend", "Draft", "Projects User", None),
	]
	return _ensure_workflow(CHANGE_WORKFLOW, "Project Change Request", states, transitions)
