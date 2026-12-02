# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Persona dashboards — server-side KPIs scoped by role. Never leak unauthorized data."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import add_days, getdate, nowdate, today


PERSONA_PRIORITY = [
	("Super Admin", "System Manager"),
	("HR Admin", "HR Admin"),
	("HR Manager", "HR Manager"),
	("Payroll Admin", "Payroll Admin"),
	("Finance Manager", "Finance Manager"),
	("HR Executive", "HR Executive"),
	("Department Manager", "Department Manager"),
	("Reporting Manager", "Reporting Manager"),
	("Employee", "Employee"),
]


def _roles() -> set[str]:
	return set(frappe.get_roles())


def resolve_persona() -> str:
	roles = _roles()
	if "System Manager" in roles or "Super Admin" in roles:
		return "Super Admin"
	for label, role in PERSONA_PRIORITY:
		if role in roles:
			return label
	return "Employee"


@frappe.whitelist()
def get_dashboard() -> dict:
	"""Return persona label, KPIs, pending actions, and navigation for the logged-in user."""
	if frappe.session.user == "Guest":
		frappe.throw(_("Login required"), frappe.AuthenticationError)

	persona = resolve_persona()
	builder = {
		"Super Admin": _admin_dashboard,
		"HR Admin": _hr_dashboard,
		"HR Manager": _hr_dashboard,
		"HR Executive": _hr_exec_dashboard,
		"Payroll Admin": _payroll_dashboard,
		"Finance Manager": _finance_dashboard,
		"Department Manager": _manager_dashboard,
		"Reporting Manager": _manager_dashboard,
		"Employee": _employee_dashboard,
	}.get(persona, _employee_dashboard)

	data = builder()
	data["persona"] = persona
	data["roles"] = sorted(_roles())
	data["user"] = frappe.session.user
	data["full_name"] = frappe.db.get_value("User", frappe.session.user, "full_name")
	data["server_date"] = today()
	return data


def _employee_for_user() -> str | None:
	return frappe.db.get_value("Employee", {"user_id": frappe.session.user, "status": "Active"}, "name")


def _employee_dashboard() -> dict:
	employee = _employee_for_user()
	kpis = []
	pending = []
	if employee:
		att = frappe.db.get_value(
			"Attendance",
			{"employee": employee, "attendance_date": today(), "docstatus": ["<", 2]},
			"status",
		)
		kpis.append({"label": "Today", "value": att or "Not marked", "tone": "info"})
		open_leaves = frappe.db.count(
			"Leave Application",
			{"employee": employee, "status": "Open", "docstatus": 0},
		)
		kpis.append({"label": "Open leave requests", "value": open_leaves, "tone": "warn" if open_leaves else "ok"})
		slip = frappe.db.get_value(
			"Salary Slip",
			{"employee": employee, "docstatus": 1},
			["name", "net_pay", "end_date"],
			order_by="end_date desc",
			as_dict=True,
		)
		if slip:
			kpis.append({"label": "Latest net pay", "value": f"₹ {slip.net_pay:,.0f}", "tone": "ok"})
			pending.append({"title": "Download payslip", "route": f"/app/salary-slip/{slip.name}", "type": "payslip"})
	return {
		"kpis": kpis,
		"pending": pending,
		"nav": [
			{"label": "ESS Portal", "route": "/ess"},
			{"label": "Help / Onboarding", "route": "/hr-help"},
			{"label": "Leave", "route": "/app/leave-application"},
			{"label": "Attendance", "route": "/app/attendance"},
			{"label": "Payslips", "route": "/app/salary-slip"},
		],
		"quick_actions": [
			{"label": "Check in / out", "route": "/ess#attendance"},
			{"label": "Apply leave", "route": "/ess#leave"},
			{"label": "Grant location consent", "route": "/ess#help"},
		],
	}


def _hr_dashboard() -> dict:
	company_filter = {}
	active = frappe.db.count("Employee", {**company_filter, "status": "Active"})
	present = frappe.db.count("Attendance", {"attendance_date": today(), "status": "Present", "docstatus": 1})
	on_leave = frappe.db.count("Attendance", {"attendance_date": today(), "status": "On Leave", "docstatus": 1})
	open_leave = frappe.db.count("Leave Application", {"status": "Open", "docstatus": 0})
	corrections = frappe.db.count("Attendance Correction Request", {"docstatus": 0})
	logins_today = frappe.db.count(
		"Employee Login History",
		{"event": "Login", "timestamp": [">=", f"{today()} 00:00:00"]},
	)
	return {
		"kpis": [
			{"label": "Active employees", "value": active, "tone": "info"},
			{"label": "Present today", "value": present, "tone": "ok"},
			{"label": "On leave today", "value": on_leave, "tone": "warn"},
			{"label": "Logins today", "value": logins_today, "tone": "info"},
			{"label": "Open leave apps", "value": open_leave, "tone": "warn" if open_leave else "ok"},
			{"label": "Attendance corrections", "value": corrections, "tone": "warn" if corrections else "ok"},
		],
		"pending": _pending_docs(
			[
				("Leave Application", {"status": "Open", "docstatus": 0}),
				("Attendance Correction Request", {"docstatus": 0}),
				("Expense Claim", {"approval_status": "Draft", "docstatus": 0}),
			]
		),
		"nav": [
			{"label": "Automystics HR", "route": "/app/automystics-hr"},
			{"label": "Onboarding Help", "route": "/hr-help"},
			{"label": "Work Locations", "route": "/app/authorised-work-location"},
			{"label": "Location Consent", "route": "/app/employee-location-consent"},
			{"label": "Employees", "route": "/app/employee"},
			{"label": "Attendance", "route": "/app/attendance"},
			{"label": "Leave", "route": "/app/leave-application"},
			{"label": "Login history", "route": "/app/employee-login-history"},
			{"label": "ESS Portal", "route": "/ess"},
			{"label": "HR Home", "route": "/hr-home"},
		],
		"quick_actions": [
			{"label": "Add employee", "route": "/app/employee/new"},
			{"label": "Payroll entry", "route": "/app/payroll-entry"},
		],
	}


def _hr_exec_dashboard() -> dict:
	data = _hr_dashboard()
	data["kpis"] = data["kpis"][:4]
	return data


def _payroll_dashboard() -> dict:
	draft_slips = frappe.db.count("Salary Slip", {"docstatus": 0})
	submitted = frappe.db.count(
		"Salary Slip",
		{"docstatus": 1, "end_date": [">=", add_days(nowdate(), -40)]},
	)
	entries = frappe.db.count("Payroll Entry", {"docstatus": 0})
	return {
		"kpis": [
			{"label": "Draft salary slips", "value": draft_slips, "tone": "warn" if draft_slips else "ok"},
			{"label": "Submitted (40d)", "value": submitted, "tone": "ok"},
			{"label": "Open payroll entries", "value": entries, "tone": "warn" if entries else "ok"},
		],
		"pending": _pending_docs(
			[
				("Payroll Entry", {"docstatus": 0}),
				("Salary Slip", {"docstatus": 0}),
			]
		),
		"nav": [
			{"label": "Payroll Entry", "route": "/app/payroll-entry"},
			{"label": "Salary Slip", "route": "/app/salary-slip"},
			{"label": "Salary Structure", "route": "/app/salary-structure"},
			{"label": "HR Home", "route": "/hr-home"},
		],
		"quick_actions": [{"label": "New payroll entry", "route": "/app/payroll-entry/new"}],
	}


def _finance_dashboard() -> dict:
	return {
		"kpis": [
			{
				"label": "Payroll JEs (30d)",
				"value": frappe.db.count(
					"Journal Entry",
					{"voucher_type": ["in", ["Journal Entry", "Bank Entry"]], "docstatus": 1},
				),
				"tone": "info",
			},
			{
				"label": "Open payroll entries",
				"value": frappe.db.count("Payroll Entry", {"docstatus": ["<", 2]}),
				"tone": "warn",
			},
		],
		"pending": _pending_docs([("Payroll Entry", {"docstatus": 1})]),
		"nav": [
			{"label": "Journal Entry", "route": "/app/journal-entry"},
			{"label": "Payroll Entry", "route": "/app/payroll-entry"},
			{"label": "HR Home", "route": "/hr-home"},
		],
		"quick_actions": [],
	}


def _manager_dashboard() -> dict:
	employee = _employee_for_user()
	team = []
	if employee:
		team = frappe.get_all(
			"Employee",
			filters={"reports_to": employee, "status": "Active"},
			pluck="name",
		)
		# Department managers: employees in same department
		if "Department Manager" in _roles():
			dept = frappe.db.get_value("Employee", employee, "department")
			if dept:
				team = list(
					set(team)
					| set(
						frappe.get_all(
							"Employee",
							filters={"department": dept, "status": "Active"},
							pluck="name",
						)
					)
				)
	present = 0
	if team:
		present = frappe.db.count(
			"Attendance",
			{"employee": ["in", team], "attendance_date": today(), "status": "Present", "docstatus": 1},
		)
	open_leave = (
		frappe.db.count(
			"Leave Application",
			{"employee": ["in", team], "status": "Open", "docstatus": 0},
		)
		if team
		else 0
	)
	return {
		"kpis": [
			{"label": "Team size", "value": len(team), "tone": "info"},
			{"label": "Present today", "value": present, "tone": "ok"},
			{"label": "Pending leave", "value": open_leave, "tone": "warn" if open_leave else "ok"},
		],
		"pending": _pending_docs(
			[("Leave Application", {"employee": ["in", team], "status": "Open", "docstatus": 0})]
			if team
			else []
		),
		"nav": [
			{"label": "Team leave", "route": "/app/leave-application"},
			{"label": "Attendance", "route": "/app/attendance"},
			{"label": "ESS", "route": "/ess"},
			{"label": "HR Home", "route": "/hr-home"},
		],
		"quick_actions": [{"label": "Approve leave", "route": "/app/leave-application"}],
	}


def _admin_dashboard() -> dict:
	base = _hr_dashboard()
	base["kpis"].insert(
		0,
		{
			"label": "Users",
			"value": frappe.db.count("User", {"enabled": 1}),
			"tone": "info",
		},
	)
	base["nav"] = [
		{"label": "System Settings", "route": "/app/system-settings"},
		{"label": "Role", "route": "/app/role"},
		*base["nav"],
	]
	return base


def _pending_docs(specs: list[tuple[str, dict]]) -> list[dict]:
	out = []
	for doctype, filters in specs:
		if not frappe.db.exists("DocType", doctype):
			continue
		# Skip empty employee in filters
		if "employee" in filters and filters["employee"] == ["in", []]:
			continue
		try:
			rows = frappe.get_all(
				doctype,
				filters=filters,
				fields=["name", "modified"],
				order_by="modified desc",
				limit=5,
			)
		except Exception:
			continue
		for r in rows:
			out.append(
				{
					"title": f"{doctype}: {r.name}",
					"route": f"/app/{frappe.scrub(doctype)}/{r.name}",
					"type": doctype,
				}
			)
	return out
