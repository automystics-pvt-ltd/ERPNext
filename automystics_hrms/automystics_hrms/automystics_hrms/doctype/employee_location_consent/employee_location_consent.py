# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class EmployeeLocationConsent(Document):
	def validate(self) -> None:
		if self.consent_given and not self.consent_on:
			self.consent_on = now_datetime()
		if self.consent_given and not self.ip_address and getattr(frappe.local, "request_ip", None):
			self.ip_address = frappe.local.request_ip

	def on_submit(self) -> None:
		if not self.consent_given:
			frappe.throw(_("Cannot submit without consent."))
