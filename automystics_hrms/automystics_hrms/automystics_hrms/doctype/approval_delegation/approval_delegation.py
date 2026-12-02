# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class ApprovalDelegation(Document):
	def validate(self) -> None:
		if self.delegator == self.delegate:
			frappe.throw("Delegator and Delegate must be different users")
		if getdate(self.to_date) < getdate(self.from_date):
			frappe.throw("To Date cannot be before From Date")
