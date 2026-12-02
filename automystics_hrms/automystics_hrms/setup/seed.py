# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent seed for Automystics HR demo / smoke tests."""

from __future__ import annotations

import frappe
from frappe.utils import add_days, getdate, nowdate


def run() -> dict:
	_ensure_warehouse_types()
	_ensure_genders()
	company = _ensure_company()
	dept = _ensure_department(company)
	desig = _ensure_designation()
	holiday = _ensure_holiday_list(company)
	shift = _ensure_shift(company, holiday)
	employees = _ensure_employees(company, dept, desig, holiday, shift)
	_ensure_work_location(company)
	return {
		"company": company,
		"department": dept,
		"designation": desig,
		"holiday_list": holiday,
		"shift": shift,
		"employees": employees,
	}


def _ensure_warehouse_types() -> None:
	for name in ("Transit", "Stores", "Work In Progress", "Finished Goods"):
		if frappe.db.exists("Warehouse Type", name):
			continue
		frappe.get_doc({"doctype": "Warehouse Type", "name": name}).insert(ignore_permissions=True)


def _ensure_genders() -> None:
	for name in ("Male", "Female", "Other"):
		if frappe.db.exists("Gender", name):
			continue
		frappe.get_doc({"doctype": "Gender", "gender": name}).insert(ignore_permissions=True)


def _ensure_company() -> str:
	name = "Automystics India Pvt Ltd"
	if frappe.db.exists("Company", name):
		return name
	abbr = "AIPL"
	company = frappe.get_doc(
		{
			"doctype": "Company",
			"company_name": name,
			"abbr": abbr,
			"default_currency": "INR",
			"country": "India",
			"chart_of_accounts": "Standard",
		}
	)
	company.insert(ignore_permissions=True)
	return company.name


def _ensure_department(company: str) -> str:
	name = f"Human Resources - {frappe.get_cached_value('Company', company, 'abbr')}"
	# ERPNext often creates HR dept on company create; find or create
	existing = frappe.db.get_value("Department", {"company": company, "department_name": "Human Resources"})
	if existing:
		return existing
	doc = frappe.get_doc(
		{
			"doctype": "Department",
			"department_name": "Human Resources",
			"company": company,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_designation() -> str:
	if frappe.db.exists("Designation", "Software Engineer"):
		return "Software Engineer"
	doc = frappe.get_doc({"doctype": "Designation", "designation_name": "Software Engineer"})
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_holiday_list(company: str) -> str:
	name = f"{company} Holidays {getdate(nowdate()).year}"
	if frappe.db.exists("Holiday List", name):
		return name
	year = getdate(nowdate()).year
	doc = frappe.get_doc(
		{
			"doctype": "Holiday List",
			"holiday_list_name": name,
			"from_date": f"{year}-01-01",
			"to_date": f"{year}-12-31",
			"holidays": [
				{"holiday_date": f"{year}-01-26", "description": "Republic Day"},
				{"holiday_date": f"{year}-08-15", "description": "Independence Day"},
				{"holiday_date": f"{year}-10-02", "description": "Gandhi Jayanti"},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_shift(company: str, holiday_list: str) -> str:
	name = "General Shift"
	if frappe.db.exists("Shift Type", name):
		return name
	doc = frappe.get_doc(
		{
			"doctype": "Shift Type",
			"name": name,
			"start_time": "09:30:00",
			"end_time": "18:30:00",
			"holiday_list": holiday_list,
			"enable_auto_attendance": 1,
			"determine_check_in_and_check_out": "Alternating entries as IN and OUT during the same shift",
			"working_hours_threshold_for_absent": 2,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_employees(company, department, designation, holiday_list, shift) -> list[str]:
	created = []
	people = [
		{"first_name": "Asha", "last_name": "Verma", "gender": "Female", "date_of_joining": add_days(nowdate(), -120)},
		{"first_name": "Rohit", "last_name": "Nair", "gender": "Male", "date_of_joining": add_days(nowdate(), -40)},
	]
	for person in people:
		full = f"{person['first_name']} {person['last_name']}"
		existing = frappe.db.get_value("Employee", {"employee_name": full, "company": company})
		if existing:
			created.append(existing)
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Employee",
				"first_name": person["first_name"],
				"last_name": person["last_name"],
				"gender": person["gender"],
				"date_of_joining": person["date_of_joining"],
				"date_of_birth": "1992-05-15",
				"company": company,
				"department": department,
				"designation": designation,
				"holiday_list": holiday_list,
				"default_shift": shift,
				"status": "Active",
			}
		)
		doc.insert(ignore_permissions=True)
		created.append(doc.name)
	return created


def _ensure_work_location(company: str) -> str:
	name = "HQ Bengaluru"
	if frappe.db.exists("Authorised Work Location", name):
		return name
	doc = frappe.get_doc(
		{
			"doctype": "Authorised Work Location",
			"name": name,
			"location_name": name,
			"company": company,
			"is_active": 1,
			"radius_meters": 300,
			"latitude": 12.9716,
			"longitude": 77.5946,
			"address": "Bengaluru HQ",
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name
