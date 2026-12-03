# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import date_diff, flt, getdate, nowdate


def execute(filters=None):
	columns = [
		{"label": _("Project"), "fieldname": "name", "fieldtype": "Link", "options": "Project", "width": 140},
		{"label": _("Project Name"), "fieldname": "project_name", "fieldtype": "Data", "width": 180},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("% Complete"), "fieldname": "percent_complete", "fieldtype": "Percent", "width": 100},
		{"label": _("Expected End"), "fieldname": "expected_end_date", "fieldtype": "Date", "width": 110},
		{"label": _("Open Tasks"), "fieldname": "open_tasks", "fieldtype": "Int", "width": 100},
		{"label": _("Overdue Tasks"), "fieldname": "overdue_tasks", "fieldtype": "Int", "width": 110},
		{"label": _("Days Late"), "fieldname": "days_late", "fieldtype": "Int", "width": 90},
	]
	today = getdate(nowdate())
	projects = frappe.get_all(
		"Project",
		fields=["name", "project_name", "status", "percent_complete", "expected_end_date"],
		filters={"status": ["!=", "Cancelled"]},
		limit_page_length=500,
	)
	data = []
	for p in projects:
		open_tasks = frappe.db.count(
			"Task",
			{"project": p.name, "status": ["not in", ["Completed", "Cancelled", "Template"]]},
		)
		overdue = frappe.db.sql(
			"""
			select count(*) from `tabTask`
			where project=%s and status not in ('Completed','Cancelled','Template')
			and exp_end_date is not null and exp_end_date < %s
			""",
			(p.name, today),
		)[0][0]
		days_late = 0
		if p.expected_end_date and getdate(p.expected_end_date) < today and p.status == "Open":
			days_late = date_diff(today, getdate(p.expected_end_date))
		data.append(
			{
				**p,
				"percent_complete": flt(p.percent_complete),
				"open_tasks": open_tasks,
				"overdue_tasks": int(overdue or 0),
				"days_late": days_late,
			}
		)
	return columns, data
