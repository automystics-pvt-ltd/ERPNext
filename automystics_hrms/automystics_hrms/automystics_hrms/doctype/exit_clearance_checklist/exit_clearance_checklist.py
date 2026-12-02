# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

import frappe
from frappe import _
from frappe.model.document import Document


class ExitClearanceChecklist(Document):
	def validate(self) -> None:
		if not self.items:
			frappe.throw(_("Add at least one clearance item."))

	def on_submit(self) -> None:
		pending = [row for row in self.items if row.status == "Pending"]
		if pending:
			frappe.throw(_("All clearance items must be Cleared or Not Applicable before submit."))
