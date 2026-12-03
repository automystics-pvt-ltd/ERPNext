# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Contract guards — dates and renewal sanity."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import getdate


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_validate_dates(doc)
	_default_renewal_date(doc)


def _validate_dates(doc) -> None:
	if doc.start_date and doc.end_date and getdate(doc.end_date) < getdate(doc.start_date):
		frappe.throw(_("Contract End Date cannot be before Start Date."), title=_("Invalid Dates"))
	if doc.meta.has_field("custom_renewal_date") and doc.get("custom_renewal_date") and doc.end_date:
		# Renewal may equal end_date; reject only if far before start
		if doc.start_date and getdate(doc.custom_renewal_date) < getdate(doc.start_date):
			frappe.throw(_("Renewal Date cannot be before Start Date."), title=_("Invalid Renewal"))


def _default_renewal_date(doc) -> None:
	if not doc.meta.has_field("custom_renewal_date"):
		return
	if doc.custom_renewal_date or not doc.end_date:
		return
	doc.custom_renewal_date = doc.end_date
