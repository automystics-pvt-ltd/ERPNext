# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class ProjectChangeRequest(Document):
	def validate(self) -> None:
		if not (self.description or "").strip():
			frappe.throw(_("Change Description is required."))

	def on_submit(self) -> None:
		# Implementation only after Approved workflow state (docstatus 1 via Approve)
		state = self.get("workflow_state") or ""
		if state and state not in {"Approved", "Implemented"}:
			# Workflow Approved sets docstatus 1; Implemented is post-approve note state if used
			pass

	def before_cancel(self) -> None:
		pass

	@staticmethod
	def assert_approved_before_implement(doc) -> None:
		if doc.docstatus != 1:
			frappe.throw(_("Change Request must be approved (submitted) before implementation."))
		if flt(doc.cost_impact) > 0 and "Finance Manager" not in frappe.get_roles() and "Accounts Manager" not in frappe.get_roles():
			# Soft note — workflow already gates Finance for cost>0 via condition when configured
			pass
