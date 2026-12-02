# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.utils import add_days, getdate, nowdate


def send_leave_balance_reminders() -> None:
	"""Notify HR Admins when leave allocations expire within 14 days."""
	cutoff = add_days(nowdate(), 14)
	rows = frappe.get_all(
		"Leave Allocation",
		filters={"docstatus": 1, "to_date": ["between", [nowdate(), cutoff]]},
		fields=["name", "employee", "employee_name", "leave_type", "to_date", "company"],
		limit=100,
	)
	if not rows:
		return

	recipients = frappe.get_all(
		"Has Role",
		filters={"role": ["in", ["HR Admin", "HR Manager"]], "parenttype": "User"},
		pluck="parent",
	)
	recipients = [u for u in set(recipients) if u and u != "Administrator"]
	if not recipients:
		return

	lines = [
		f"- {r.employee_name} ({r.employee}): {r.leave_type} ends {getdate(r.to_date)}" for r in rows
	]
	frappe.sendmail(
		recipients=recipients,
		subject="Leave allocations expiring soon",
		message="<br>".join(["The following leave allocations expire within 14 days:", *lines]),
		delayed=True,
	)
