# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

import frappe
from frappe import _
from frappe.model.document import Document


class AuthorisedWorkLocation(Document):
	def validate(self) -> None:
		if self.radius_meters is not None and self.radius_meters <= 0:
			frappe.throw(_("Radius must be greater than zero."))
