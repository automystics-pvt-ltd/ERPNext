# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class CompanyPolicy(Document):
	def before_insert(self) -> None:
		if not self.published_by:
			self.published_by = frappe.session.user
		if not self.published_on:
			self.published_on = now_datetime()

	def validate(self) -> None:
		if self.effective_to and self.effective_from and self.effective_to < self.effective_from:
			frappe.throw("Effective To cannot be before Effective From")
