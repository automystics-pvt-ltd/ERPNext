# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import get_datetime, getdate, now_datetime, nowdate


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 140},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 160},
		{"label": _("Exception"), "fieldname": "exception_type", "fieldtype": "Data", "width": 160},
		{"label": _("Date"), "fieldname": "attendance_date", "fieldtype": "Date", "width": 110},
		{"label": _("Detail"), "fieldname": "detail", "fieldtype": "Data", "width": 280},
		{"label": _("Severity"), "fieldname": "severity", "fieldtype": "Data", "width": 90},
	]
	return columns, _get_data(filters)


def _get_data(filters: dict) -> list[dict]:
	company = filters.get("company")
	from_date = getdate(filters.get("from_date") or nowdate())
	to_date = getdate(filters.get("to_date") or nowdate())
	emp_filters = {"status": "Active"}
	if company:
		emp_filters["company"] = company
	employees = frappe.get_all(
		"Employee", filters=emp_filters, fields=["name", "employee_name", "company"]
	)
	rows: list[dict] = []
	for emp in employees:
		checkins = frappe.get_all(
			"Employee Checkin",
			filters={
				"employee": emp.name,
				"time": ["between", [f"{from_date} 00:00:00", f"{to_date} 23:59:59"]],
			},
			fields=["name", "log_type", "time", "shift"],
			order_by="time asc",
		)
		# Missing OUT: last log is IN
		if checkins and checkins[-1].log_type == "IN":
			age_h = (now_datetime() - get_datetime(checkins[-1].time)).total_seconds() / 3600.0
			if age_h >= 12:
				rows.append(
					{
						"employee": emp.name,
						"employee_name": emp.employee_name,
						"exception_type": "Missing Checkout",
						"attendance_date": getdate(checkins[-1].time),
						"detail": f"Open IN since {checkins[-1].time} ({age_h:.1f}h)",
						"severity": "High",
					}
				)
		# Duplicate same-type punches same day
		by_day: dict = {}
		for c in checkins:
			day = str(getdate(c.time))
			by_day.setdefault(day, []).append(c)
		for day, logs in by_day.items():
			ins = [l for l in logs if l.log_type == "IN"]
			outs = [l for l in logs if l.log_type == "OUT"]
			if len(ins) > 1:
				rows.append(
					{
						"employee": emp.name,
						"employee_name": emp.employee_name,
						"exception_type": "Duplicate IN",
						"attendance_date": day,
						"detail": f"{len(ins)} IN punches",
						"severity": "Medium",
					}
				)
			if len(outs) > 1:
				rows.append(
					{
						"employee": emp.name,
						"employee_name": emp.employee_name,
						"exception_type": "Duplicate OUT",
						"attendance_date": day,
						"detail": f"{len(outs)} OUT punches",
						"severity": "Medium",
					}
				)
			if not logs:
				continue
		# No attendance row but had checkin expectation via shift assignment
		# (lightweight: flag days with single unpaired punch)
		for day, logs in by_day.items():
			if len(logs) == 1:
				rows.append(
					{
						"employee": emp.name,
						"employee_name": emp.employee_name,
						"exception_type": "Unpaired Punch",
						"attendance_date": day,
						"detail": f"Only {logs[0].log_type} at {logs[0].time}",
						"severity": "Medium",
					}
				)

	# Open correction requests
	if frappe.db.exists("DocType", "Attendance Correction Request"):
		open_corr = frappe.get_all(
			"Attendance Correction Request",
			filters={"docstatus": 0},
			fields=["employee", "employee_name", "attendance_date", "correction_type", "name"],
			limit=100,
		)
		for c in open_corr:
			rows.append(
				{
					"employee": c.employee,
					"employee_name": c.employee_name,
					"exception_type": "Open Correction Request",
					"attendance_date": c.attendance_date,
					"detail": f"{c.correction_type} ({c.name})",
					"severity": "Low",
				}
			)
	return rows
