# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Timesheet — only Approved workflow counts as billable."""

from __future__ import annotations

import frappe
from frappe import _


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	if doc.meta.has_field("custom_billable_approved"):
		approved = (doc.get("workflow_state") or "") == "Approved" and int(doc.docstatus) == 1
		doc.custom_billable_approved = 1 if approved else 0


def on_submit(doc, method: str | None = None) -> None:
	if doc.meta.has_field("workflow_state"):
		state = doc.get("workflow_state") or ""
		if state and state != "Approved":
			# Allow System Manager force-submit; otherwise require Approved
			if "System Manager" not in frappe.get_roles() and frappe.session.user != "Administrator":
				frappe.throw(
					_("Submit Timesheet via Workflow Approve so it is marked Billable Approved."),
					title=_("Approval Required"),
				)
	if doc.meta.has_field("custom_billable_approved"):
		doc.db_set("custom_billable_approved", 1, update_modified=False)
