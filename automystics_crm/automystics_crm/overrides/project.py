# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Project conversion guards + lifecycle sync (workflow_state ↔ status)."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import today

ACTIVE_STATUSES = {"Open", "Completed", "On hold"}

# Map Automystics lifecycle workflow states → native Project.status
LIFECYCLE_TO_STATUS = {
	"Planning": "Open",
	"Active": "Open",
	"On Hold": "On hold",
	"Completed": "Completed",
	"Closed": "Completed",
	"Cancelled": "Cancelled",
}


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	if getattr(frappe.flags, "ignore_project_conversion_guard", False):
		return
	_guard_duplicate_sales_order(doc)
	_guard_duplicate_opportunity(doc)
	_sync_lifecycle_status(doc)
	_require_hold_or_cancel_reason(doc)
	_guard_complete_with_open_tasks(doc)


def on_update(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_stamp_closed_on(doc)


def _guard_duplicate_sales_order(doc) -> None:
	if not doc.sales_order:
		return
	if doc.status == "Cancelled":
		return
	filters = {
		"sales_order": doc.sales_order,
		"name": ["!=", doc.name or ""],
		"status": ["!=", "Cancelled"],
	}
	existing = frappe.get_all("Project", filters=filters, pluck="name", limit_page_length=5)
	if existing:
		frappe.throw(
			_(
				"Sales Order {0} already has Project {1}. "
				"Do not create a second Project from the same order."
			).format(doc.sales_order, ", ".join(existing)),
			title=_("Duplicate Project"),
		)


def _guard_duplicate_opportunity(doc) -> None:
	if not doc.meta.has_field("custom_opportunity"):
		return
	opp = doc.get("custom_opportunity")
	if not opp:
		return
	if doc.status == "Cancelled":
		return
	existing = frappe.get_all(
		"Project",
		filters={
			"custom_opportunity": opp,
			"name": ["!=", doc.name or ""],
			"status": ["!=", "Cancelled"],
		},
		pluck="name",
		limit_page_length=5,
	)
	if existing:
		frappe.throw(
			_(
				"Opportunity {0} already has Project {1}. "
				"Link the existing Project or cancel it before creating another."
			).format(opp, ", ".join(existing)),
			title=_("Duplicate Project"),
		)


def _sync_lifecycle_status(doc) -> None:
	if not doc.meta.has_field("workflow_state"):
		return
	state = doc.get("workflow_state")
	if not state:
		return
	mapped = LIFECYCLE_TO_STATUS.get(state)
	if mapped and doc.status != mapped:
		doc.status = mapped


def _require_hold_or_cancel_reason(doc) -> None:
	state = doc.get("workflow_state") if doc.meta.has_field("workflow_state") else None
	status = doc.status

	if status == "On hold" or state == "On Hold":
		if doc.meta.has_field("custom_hold_reason") and not (doc.get("custom_hold_reason") or "").strip():
			frappe.throw(_("Hold Reason is required when putting a Project On Hold."), title=_("Hold Reason"))

	if status == "Cancelled" or state == "Cancelled":
		if doc.meta.has_field("custom_cancel_reason") and not (doc.get("custom_cancel_reason") or "").strip():
			frappe.throw(_("Cancel Reason is required when cancelling a Project."), title=_("Cancel Reason"))


def _guard_complete_with_open_tasks(doc) -> None:
	state = doc.get("workflow_state") if doc.meta.has_field("workflow_state") else None
	if doc.status not in {"Completed"} and state not in {"Completed", "Closed"}:
		return
	if not doc.name:
		return
	open_tasks = frappe.get_all(
		"Task",
		filters={
			"project": doc.name,
			"status": ["not in", ["Completed", "Cancelled", "Template"]],
		},
		pluck="name",
		limit_page_length=10,
	)
	if open_tasks:
		frappe.throw(
			_(
				"Cannot complete/close Project while open tasks remain: {0}. "
				"Complete or cancel them first."
			).format(", ".join(open_tasks[:8])),
			title=_("Open Tasks"),
		)


def _stamp_closed_on(doc) -> None:
	if not doc.meta.has_field("custom_closed_on"):
		return
	state = doc.get("workflow_state") if doc.meta.has_field("workflow_state") else None
	if state == "Closed" and not doc.get("custom_closed_on"):
		doc.db_set("custom_closed_on", today(), update_modified=False)
