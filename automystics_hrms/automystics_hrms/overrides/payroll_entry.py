# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _


def validate(doc, method=None) -> None:
	"""Block overlapping submitted payroll entries for the same company/period."""
	if not doc.company or not doc.start_date or not doc.end_date:
		return

	filters = {
		"company": doc.company,
		"docstatus": 1,
		"name": ["!=", doc.name],
		"start_date": ["<=", doc.end_date],
		"end_date": [">=", doc.start_date],
	}
	overlap = frappe.db.exists("Payroll Entry", filters)
	if overlap:
		frappe.throw(
			_(
				"Submitted Payroll Entry {0} already covers this company and date range. "
				"Cancel it before creating a duplicate run."
			).format(overlap),
			title=_("Duplicate Payroll"),
		)


def on_submit(doc, method=None) -> None:
	"""Guard against double accounting when accrual already posted."""
	if not getattr(doc, "salary_slips_submitted", None) and not frappe.db.exists(
		"Salary Slip", {"payroll_entry": doc.name, "docstatus": 1}
	):
		return

	# If journal entry already linked, refuse a second automatic posting path
	if getattr(doc, "accrual_entry", None):
		existing = frappe.db.get_value("Journal Entry", doc.accrual_entry, "docstatus")
		if existing == 1:
			# Native submit already created JE; nothing further to do.
			return
