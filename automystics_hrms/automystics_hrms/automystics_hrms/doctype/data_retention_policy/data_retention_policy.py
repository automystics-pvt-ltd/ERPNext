# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.model.document import Document


class DataRetentionPolicy(Document):
	def validate(self) -> None:
		if self.retention_days is not None and self.retention_days < 1:
			frappe.throw("Retention Days must be at least 1")
