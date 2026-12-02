# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class PolicyAcknowledgement(Document):
	def validate(self) -> None:
		if not self.acknowledged_on:
			self.acknowledged_on = now_datetime()
		if not self.ip_address:
			self.ip_address = frappe.local.request_ip if getattr(frappe.local, "request_ip", None) else None
		# One acknowledgement per employee+policy+version
		existing = frappe.db.exists(
			"Policy Acknowledgement",
			{
				"employee": self.employee,
				"policy": self.policy,
				"policy_version": self.policy_version,
				"name": ["!=", self.name],
			},
		)
		if existing:
			frappe.throw(f"Policy already acknowledged ({existing})")
