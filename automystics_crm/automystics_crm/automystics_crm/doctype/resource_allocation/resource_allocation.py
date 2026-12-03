# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate


class ResourceAllocation(Document):
	def validate(self) -> None:
		self._validate_dates()
		self._validate_capacity()
		self._validate_leave_conflict()

	def _validate_dates(self) -> None:
		if self.from_date and self.to_date and getdate(self.to_date) < getdate(self.from_date):
			frappe.throw(_("To Date cannot be before From Date."))

	def _validate_capacity(self) -> None:
		pct = flt(self.allocation_percentage)
		if pct <= 0:
			frappe.throw(_("Allocation % must be greater than zero."))
		if pct > 100:
			frappe.throw(_("A single allocation cannot exceed 100%."))

		filters = {
			"employee": self.employee,
			"docstatus": ["<", 2],
			"name": ["!=", self.name or ""],
			"from_date": ["<=", self.to_date],
			"to_date": [">=", self.from_date],
		}
		# Include draft + submitted overlapping rows
		others = frappe.get_all(
			"Resource Allocation",
			filters=filters,
			fields=["name", "allocation_percentage", "project", "docstatus"],
		)
		# Only count submitted (1) and this draft toward capacity when submitting;
		# for drafts, still warn against total with other submitted.
		total = pct
		for row in others:
			if int(row.docstatus) == 2:
				continue
			# Count submitted always; count other drafts too to prevent stacking drafts
			total += flt(row.allocation_percentage)
		if total > 100.0001:
			frappe.throw(
				_(
					"Employee {0} would be allocated {1}% across overlapping Resource Allocations "
					"(including {2}). Cap is 100%."
				).format(self.employee, flt(total, 2), ", ".join(r.name for r in others[:5])),
				title=_("Over-allocation"),
			)

	def _validate_leave_conflict(self) -> None:
		if not frappe.db.exists("DocType", "Leave Application"):
			return
		leaves = frappe.get_all(
			"Leave Application",
			filters={
				"employee": self.employee,
				"docstatus": 1,
				"status": "Approved",
				"from_date": ["<=", self.to_date],
				"to_date": [">=", self.from_date],
			},
			pluck="name",
			limit_page_length=5,
		)
		if leaves:
			frappe.throw(
				_(
					"Employee {0} has approved Leave Application(s) overlapping this allocation: {1}."
				).format(self.employee, ", ".join(leaves)),
				title=_("Leave Conflict"),
			)
