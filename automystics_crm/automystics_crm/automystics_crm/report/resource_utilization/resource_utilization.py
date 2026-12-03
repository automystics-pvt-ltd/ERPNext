# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = filters or {}
	columns = [
		{"label": _("Employee"), "fieldname": "employee", "fieldtype": "Link", "options": "Employee", "width": 140},
		{"label": _("Employee Name"), "fieldname": "employee_name", "fieldtype": "Data", "width": 160},
		{"label": _("Project"), "fieldname": "project", "fieldtype": "Link", "options": "Project", "width": 140},
		{"label": _("Allocation %"), "fieldname": "allocation_percentage", "fieldtype": "Percent", "width": 110},
		{"label": _("From"), "fieldname": "from_date", "fieldtype": "Date", "width": 100},
		{"label": _("To"), "fieldname": "to_date", "fieldtype": "Date", "width": 100},
		{"label": _("Status"), "fieldname": "docstatus", "fieldtype": "Data", "width": 90},
	]
	if not frappe.db.exists("DocType", "Resource Allocation"):
		return columns, []

	rows = frappe.get_all(
		"Resource Allocation",
		filters={
			"docstatus": ["<", 2],
			"from_date": ["<=", filters.get("to_date")],
			"to_date": [">=", filters.get("from_date")],
		},
		fields=[
			"employee",
			"employee_name",
			"project",
			"allocation_percentage",
			"from_date",
			"to_date",
			"docstatus",
		],
		order_by="employee, from_date",
	)
	data = []
	for r in rows:
		data.append(
			{
				**r,
				"allocation_percentage": flt(r.allocation_percentage),
				"docstatus": {0: "Draft", 1: "Submitted", 2: "Cancelled"}.get(int(r.docstatus), r.docstatus),
			}
		)
	return columns, data
