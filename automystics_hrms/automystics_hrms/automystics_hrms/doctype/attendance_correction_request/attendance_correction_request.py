# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime, getdate


class AttendanceCorrectionRequest(Document):
	def validate(self) -> None:
		if self.proposed_in_time and self.proposed_out_time:
			if get_datetime(self.proposed_out_time) <= get_datetime(self.proposed_in_time):
				frappe.throw(_("Proposed Out Time must be after Proposed In Time."))

	def on_submit(self) -> None:
		self._apply_checkins()

	def _apply_checkins(self) -> None:
		"""Create Employee Checkin rows for approved missing/wrong punches."""
		if self.correction_type not in {"Missing Punch", "Wrong Punch"}:
			return
		if self.proposed_in_time:
			self._insert_checkin("IN", self.proposed_in_time)
		if self.proposed_out_time:
			self._insert_checkin("OUT", self.proposed_out_time)

	def _insert_checkin(self, log_type: str, when) -> None:
		doc = frappe.get_doc(
			{
				"doctype": "Employee Checkin",
				"employee": self.employee,
				"log_type": log_type,
				"time": when,
				"shift": self.shift,
				"device_id": f"correction:{self.name}",
				"skip_auto_attendance": 0,
			}
		)
		doc.insert(ignore_permissions=True)
