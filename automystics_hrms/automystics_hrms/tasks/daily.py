# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.utils import add_days, get_datetime, getdate, now_datetime, nowdate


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

	recipients = _users_with_roles(["HR Admin", "HR Manager"])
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


def send_missing_checkout_reminders() -> None:
	"""Alert employees (and HR) about open IN check-ins older than 12 hours."""
	cutoff = add_days(now_datetime(), 0)
	# Find latest IN without subsequent OUT
	employees = frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "user_id", "employee_name"])
	alerts = []
	for emp in employees:
		last = frappe.db.get_value(
			"Employee Checkin",
			{"employee": emp.name},
			["name", "log_type", "time"],
			order_by="time desc",
			as_dict=True,
		)
		if not last or last.log_type != "IN":
			continue
		later_out = frappe.db.exists(
			"Employee Checkin",
			{"employee": emp.name, "log_type": "OUT", "time": [">", last.time]},
		)
		if later_out:
			continue
		age_h = (now_datetime() - get_datetime(last.time)).total_seconds() / 3600.0
		if age_h < 12:
			continue
		alerts.append((emp, last, age_h))

	if not alerts:
		return

	hr = _users_with_roles(["HR Admin", "HR Manager"])
	for emp, last, age_h in alerts:
		recipients = [u for u in [emp.user_id, *hr] if u]
		if not recipients:
			continue
		frappe.sendmail(
			recipients=list(set(recipients)),
			subject=f"Missing check-out: {emp.employee_name}",
			message=(
				f"{emp.employee_name} checked in at {last.time} "
				f"({age_h:.1f}h ago) with no check-out. "
				f"Please check out via ESS (/ess) or submit an Attendance Correction Request."
			),
			delayed=True,
		)


def send_employee_document_expiry_alerts() -> None:
	"""Notify HR when Employee attachments / identity docs near expiry if fields exist."""
	# Prefer Employee fields commonly used for ID expiry; skip silently if absent.
	meta = frappe.get_meta("Employee")
	expiry_fields = [
		f.fieldname
		for f in meta.fields
		if f.fieldtype == "Date" and "expir" in (f.fieldname + (f.label or "")).lower()
	]
	if not expiry_fields:
		return

	cutoff = add_days(nowdate(), 30)
	recipients = _users_with_roles(["HR Admin", "HR Manager", "HR Executive"])
	if not recipients:
		return

	lines = []
	for fieldname in expiry_fields:
		rows = frappe.get_all(
			"Employee",
			filters={"status": "Active", fieldname: ["between", [nowdate(), cutoff]]},
			fields=["name", "employee_name", fieldname],
			limit=100,
		)
		for r in rows:
			lines.append(f"- {r.employee_name} ({r.name}): {fieldname}={r.get(fieldname)}")

	if not lines:
		return

	frappe.sendmail(
		recipients=recipients,
		subject="Employee documents expiring within 30 days",
		message="<br>".join(["The following employee dates expire soon:", *lines]),
		delayed=True,
	)


def _users_with_roles(roles: list[str]) -> list[str]:
	recipients = frappe.get_all(
		"Has Role",
		filters={"role": ["in", roles], "parenttype": "User"},
		pluck="parent",
	)
	return [u for u in set(recipients) if u and u != "Administrator"]
