# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent seed for Automystics HR demo / smoke tests."""

from __future__ import annotations

import frappe
from frappe.utils import add_days, getdate, nowdate

from automystics_hrms.setup.payroll_accounts import ensure_payroll_accounts


def run() -> dict:
	_ensure_warehouse_types()
	_ensure_genders()
	company = _ensure_company()
	dept = _ensure_department(company)
	desig = _ensure_designation()
	holiday = _ensure_holiday_list(company)
	shift = _ensure_shift(company, holiday)
	employees = _ensure_employees(company, dept, desig, holiday, shift)
	shift_assignments = _ensure_shift_assignments(company, shift, employees)
	_ensure_work_location(company)
	_ensure_holiday_assignments(company, holiday, employees)
	_ensure_fiscal_year(company)
	accounts = ensure_payroll_accounts(company)
	structure = _ensure_salary_structure(company)
	assignments = _ensure_salary_assignments(company, structure, employees)
	from automystics_hrms.setup.workflows import ensure_workflows
	from automystics_hrms.setup.enterprise import ensure_enterprise_foundations

	workflows = ensure_workflows()
	enterprise = ensure_enterprise_foundations()
	return {
		"company": company,
		"department": dept,
		"designation": desig,
		"holiday_list": holiday,
		"shift": shift,
		"employees": employees,
		"shift_assignments": shift_assignments,
		"salary_structure": structure,
		"salary_assignments": assignments,
		"payroll_accounts": accounts,
		"workflows": workflows,
		"enterprise": enterprise,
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


def _ensure_shift_assignments(company: str, shift: str, employees: list[str]) -> list[str]:
	"""Active shift assignments are required for auto-attendance from check-ins."""
	created = []
	for emp in employees:
		existing = frappe.db.get_value(
			"Shift Assignment",
			{"employee": emp, "shift_type": shift, "docstatus": 1},
			"name",
		)
		if existing:
			created.append(existing)
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Shift Assignment",
				"employee": emp,
				"company": company,
				"shift_type": shift,
				"start_date": add_days(nowdate(), -30),
				"status": "Active",
			}
		)
		doc.insert(ignore_permissions=True)
		doc.submit()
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


def _ensure_holiday_assignments(company: str, holiday_list: str, employees: list[str]) -> None:
	targets = [("Company", company), *[("Employee", e) for e in employees]]
	for applicable_for, assigned_to in targets:
		if frappe.db.exists("Holiday List Assignment", {"assigned_to": assigned_to, "docstatus": 1}):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Holiday List Assignment",
				"naming_series": "HR-HLA-.YYYY.-",
				"applicable_for": applicable_for,
				"assigned_to": assigned_to,
				"holiday_list": holiday_list,
				"from_date": f"{getdate(nowdate()).year}-01-01",
			}
		)
		doc.insert(ignore_permissions=True)
		doc.submit()


def _ensure_fiscal_year(company: str) -> str:
	year = getdate(nowdate()).year
	if getdate(nowdate()).month >= 4:
		name = f"{year}-{year + 1}"
		start, end = f"{year}-04-01", f"{year + 1}-03-31"
	else:
		name = f"{year - 1}-{year}"
		start, end = f"{year - 1}-04-01", f"{year}-03-31"

	if not frappe.db.exists("Fiscal Year", name):
		frappe.get_doc(
			{
				"doctype": "Fiscal Year",
				"year": name,
				"year_start_date": start,
				"year_end_date": end,
			}
		).insert(ignore_permissions=True)

	fy = frappe.get_doc("Fiscal Year", name)
	linked = [row.company for row in (fy.companies or [])]
	if company not in linked:
		fy.append("companies", {"company": company})
		fy.save(ignore_permissions=True)
	return name


def _ensure_salary_structure(company: str) -> str:
	_ensure_component(
		"Basic",
		"B",
		"Earning",
		amount=30000,
		depends_on_payment_days=1,
		amount_based_on_formula=0,
		is_tax_applicable=1,
	)
	_ensure_component(
		"HRA",
		"HRA",
		"Earning",
		formula="B * 0.4",
		depends_on_payment_days=0,
		amount_based_on_formula=1,
		is_tax_applicable=1,
	)
	_ensure_component(
		"Provident Fund",
		"PF",
		"Deduction",
		formula="B * 0.12",
		depends_on_payment_days=0,
		amount_based_on_formula=1,
		is_tax_applicable=0,
	)

	name = "Automystics Standard Monthly"
	if frappe.db.exists("Salary Structure", name):
		return name

	doc = frappe.get_doc(
		{
			"doctype": "Salary Structure",
			"name": name,
			"company": company,
			"is_active": "Yes",
			"currency": "INR",
			"payroll_frequency": "Monthly",
			"earnings": [
				{"salary_component": "Basic", "amount": 30000},
				{"salary_component": "HRA", "amount_based_on_formula": 1, "formula": "B * 0.4"},
			],
			"deductions": [
				{
					"salary_component": "Provident Fund",
					"amount_based_on_formula": 1,
					"formula": "B * 0.12",
				},
			],
		}
	)
	doc.insert(ignore_permissions=True)
	doc.submit()
	return doc.name


def _ensure_component(name: str, abbr: str, typ: str, **kwargs) -> str:
	if frappe.db.exists("Salary Component", name):
		doc = frappe.get_doc("Salary Component", name)
		changed = False
		for key, value in kwargs.items():
			if doc.get(key) != value:
				doc.set(key, value)
				changed = True
		if changed:
			doc.save(ignore_permissions=True)
		return name
	doc = frappe.get_doc(
		{
			"doctype": "Salary Component",
			"salary_component": name,
			"salary_component_abbr": abbr,
			"type": typ,
			**kwargs,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_salary_assignments(company: str, structure: str, employees: list[str]) -> list[str]:
	created = []
	for employee in employees:
		existing = frappe.db.exists(
			"Salary Structure Assignment", {"employee": employee, "docstatus": 1}
		)
		if existing:
			created.append(existing)
			continue
		joining = frappe.db.get_value("Employee", employee, "date_of_joining")
		from_date = getdate(joining) if joining else add_days(nowdate(), -30)
		# Never assign before joining
		if from_date > getdate(nowdate()):
			from_date = getdate(nowdate())
		payload = {
			"doctype": "Salary Structure Assignment",
			"employee": employee,
			"salary_structure": structure,
			"from_date": from_date,
			"company": company,
			"currency": "INR",
			"base": 30000,
		}
		# india_payroll requires Employment State when Professional Tax is enabled
		ssa_meta = frappe.get_meta("Salary Structure Assignment")
		if ssa_meta.has_field("employment_state"):
			emp_state = None
			if frappe.get_meta("Employee").has_field("employment_state"):
				emp_state = frappe.db.get_value("Employee", employee, "employment_state")
			payload["employment_state"] = emp_state or "Karnataka"
		doc = frappe.get_doc(payload)
		doc.insert(ignore_permissions=True)
		doc.submit()
		created.append(doc.name)
	return created
