# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent production masters for the active company (not demo-only).

Seeds Holiday List, Leave Period/Allocations, Shift, Salary Structure, and
employee links required for Leave / Attendance / Payroll / ESS to function.
"""

from __future__ import annotations

import frappe
from frappe.utils import getdate, nowdate

from automystics_hrms.setup.payroll_accounts import ensure_payroll_accounts
from automystics_hrms.setup.seed import (
	_ensure_fiscal_year,
	_ensure_genders,
	_ensure_holiday_assignments,
	_ensure_holiday_list,
	_ensure_salary_assignments,
	_ensure_salary_structure,
	_ensure_shift,
	_ensure_shift_assignments,
	_ensure_warehouse_types,
)


def ensure_site_masters(company: str | None = None) -> dict:
	"""Ensure operational HR masters for an existing company."""
	_ensure_warehouse_types()
	_ensure_genders()
	company = company or _default_company()
	if not company:
		frappe.throw("No Company found. Complete Habari / Setup Wizard first.")

	holiday = _ensure_holiday_list(company)
	frappe.db.set_value("Company", company, "default_holiday_list", holiday, update_modified=False)

	shift = _ensure_shift(company, holiday)
	employees = frappe.get_all(
		"Employee",
		filters={"company": company, "status": "Active"},
		pluck="name",
	)
	for emp in employees:
		if not frappe.db.get_value("Employee", emp, "holiday_list"):
			frappe.db.set_value("Employee", emp, "holiday_list", holiday, update_modified=False)
		if not frappe.db.get_value("Employee", emp, "default_shift"):
			frappe.db.set_value("Employee", emp, "default_shift", shift, update_modified=False)

	shift_assignments = _ensure_shift_assignments(company, shift, employees) if employees else []
	_ensure_holiday_assignments(company, holiday, employees)
	_ensure_fiscal_year(company)
	accounts = ensure_payroll_accounts(company)
	structure = _ensure_salary_structure(company)
	assignments = _ensure_salary_assignments(company, structure, employees) if employees else []
	leave_period = _ensure_leave_period(company)
	allocations = _ensure_leave_allocations(company, leave_period, employees) if employees else []
	payroll_period = _ensure_payroll_period(company)
	_link_admin_employee(employees)

	frappe.clear_cache()
	return {
		"company": company,
		"holiday_list": holiday,
		"shift": shift,
		"employees": employees,
		"shift_assignments": shift_assignments,
		"salary_structure": structure,
		"salary_assignments": assignments,
		"payroll_accounts": accounts,
		"leave_period": leave_period,
		"leave_allocations": allocations,
		"payroll_period": payroll_period,
	}


def _default_company() -> str | None:
	return frappe.db.get_single_value("Global Defaults", "default_company") or frappe.db.get_value(
		"Company", {}, "name", order_by="creation asc"
	)


def _ensure_leave_period(company: str) -> str:
	year = getdate(nowdate()).year
	# India FY Apr–Mar when month >= April, else previous FY
	if getdate(nowdate()).month >= 4:
		start, end = f"{year}-04-01", f"{year + 1}-03-31"
	else:
		start, end = f"{year - 1}-04-01", f"{year}-03-31"

	existing = frappe.db.get_value(
		"Leave Period",
		{"company": company, "from_date": start, "to_date": end},
		"name",
	)
	if existing:
		return existing

	doc = frappe.get_doc(
		{
			"doctype": "Leave Period",
			"company": company,
			"from_date": start,
			"to_date": end,
			"is_active": 1,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_leave_allocations(company: str, leave_period: str, employees: list[str]) -> list[str]:
	period = frappe.get_doc("Leave Period", leave_period)
	leave_types = [
		("Casual Leave", 12),
		("Sick Leave", 12),
		("Privilege Leave", 15),
	]
	created: list[str] = []
	for emp in employees:
		for leave_type, days in leave_types:
			if not frappe.db.exists("Leave Type", leave_type):
				continue
			exists = frappe.db.exists(
				"Leave Allocation",
				{
					"employee": emp,
					"leave_type": leave_type,
					"from_date": period.from_date,
					"to_date": period.to_date,
					"docstatus": 1,
				},
			)
			if exists:
				created.append(exists)
				continue
			doc = frappe.get_doc(
				{
					"doctype": "Leave Allocation",
					"naming_series": "HR-LAL-.YYYY.-",
					"employee": emp,
					"leave_type": leave_type,
					"from_date": period.from_date,
					"to_date": period.to_date,
					"new_leaves_allocated": days,
					"total_leaves_allocated": days,
					"carry_forward": 0,
					"leave_period": leave_period,
					"company": company,
				}
			)
			doc.insert(ignore_permissions=True)
			doc.submit()
			created.append(doc.name)
	return created


def _ensure_payroll_period(company: str) -> str:
	"""Create an India FY payroll period with monthly rows when missing."""
	year = getdate(nowdate()).year
	if getdate(nowdate()).month >= 4:
		start, end = f"{year}-04-01", f"{year + 1}-03-31"
		name = f"{year}-{str(year + 1)[2:]} Payroll"
	else:
		start, end = f"{year - 1}-04-01", f"{year}-03-31"
		name = f"{year - 1}-{str(year)[2:]} Payroll"

	existing = frappe.db.get_value(
		"Payroll Period",
		{"company": company, "start_date": start, "end_date": end},
		"name",
	)
	if existing:
		return existing
	if frappe.db.exists("Payroll Period", name):
		return name

	# Build monthly period rows
	from calendar import monthrange
	from datetime import date

	start_d = getdate(start)
	end_d = getdate(end)
	periods = []
	cursor = date(start_d.year, start_d.month, 1)
	while cursor <= end_d:
		last = monthrange(cursor.year, cursor.month)[1]
		row_start = date(cursor.year, cursor.month, 1)
		row_end = date(cursor.year, cursor.month, last)
		if row_end > end_d:
			row_end = end_d
		if row_start < start_d:
			row_start = start_d
		periods.append({"start_date": row_start, "end_date": row_end})
		if cursor.month == 12:
			cursor = date(cursor.year + 1, 1, 1)
		else:
			cursor = date(cursor.year, cursor.month + 1, 1)

	doc = frappe.get_doc(
		{
			"doctype": "Payroll Period",
			"name": name,
			"company": company,
			"start_date": start,
			"end_date": end,
			"periods": periods,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _link_admin_employee(employees: list[str]) -> None:
	"""Ensure Administrator can open ESS via a linked employee when none exists."""
	if not employees:
		return
	if frappe.db.exists("Employee", {"user_id": "Administrator"}):
		return
	# Prefer Smoke Test / first unlinked employee
	target = None
	for emp in employees:
		if not frappe.db.get_value("Employee", emp, "user_id"):
			target = emp
			break
	if not target:
		return
	frappe.db.set_value("Employee", target, "user_id", "Administrator", update_modified=False)
