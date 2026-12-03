# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Quotation commercial guards — discount threshold awareness."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt

from automystics_crm.constants import QUOTATION_DISCOUNT_THRESHOLD_PCT


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_warn_or_block_unapproved_high_discount_submit(doc)


def _warn_or_block_unapproved_high_discount_submit(doc) -> None:
	"""If Workflow is active, high discount must reach Approved via Finance path before submit.

	When workflow_state is present and discount ≥ threshold, refuse direct submit from Draft
	(bypassing workflow) unless Administrator / System Manager.
	"""
	if cint_docstatus_changing_to_submit(doc) is False:
		return

	discount = flt(doc.additional_discount_percentage)
	if discount < float(QUOTATION_DISCOUNT_THRESHOLD_PCT):
		return

	if not doc.meta.has_field("workflow_state"):
		return

	state = doc.get("workflow_state") or ""
	if state == "Approved":
		return

	# Allow System Manager to force-submit for data fixes
	if "System Manager" in frappe.get_roles() or frappe.session.user == "Administrator":
		return

	frappe.throw(
		_(
			"Discount {0}% is at or above the {1}% policy threshold. "
			"Use Workflow: Submit for Approval → Request Finance / Finance Approve before submit."
		).format(discount, QUOTATION_DISCOUNT_THRESHOLD_PCT),
		title=_("Finance Approval Required"),
	)


def cint_docstatus_changing_to_submit(doc) -> bool:
	"""True when this save is transitioning draft → submitted."""
	if doc.docstatus != 1:
		return False
	if doc.is_new():
		return True
	prev = frappe.db.get_value(doc.doctype, doc.name, "docstatus")
	return int(prev or 0) == 0
