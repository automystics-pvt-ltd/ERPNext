# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today


class ProjectDeliverable(Document):
	def validate(self) -> None:
		if self.customer_accepted:
			self.status = "Accepted"
			if not self.accepted_on:
				self.accepted_on = today()
			if not self.accepted_by:
				self.accepted_by = frappe.session.user
		elif self.status == "Accepted" and not self.customer_accepted:
			frappe.throw(_("Set Customer Accepted to mark deliverable Accepted."))
