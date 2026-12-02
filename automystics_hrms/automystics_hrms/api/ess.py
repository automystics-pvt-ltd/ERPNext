# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Employee Self-Service APIs — mobile + desktop. Attendance is never implied by login."""

from __future__ import annotations

from datetime import timedelta

import frappe
from frappe import _
from frappe.utils import flt, get_datetime, getdate, now_datetime, today


def _require_employee() -> str:
	user = frappe.session.user
	if user in ("Guest",):
		frappe.throw(_("Login required"), frappe.AuthenticationError)
	employee = frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, "name")
	if not employee and "System Manager" not in frappe.get_roles():
		frappe.throw(_("No Active Employee linked to your user."), frappe.PermissionError)
	return employee or ""


def _parse_device(user_agent: str | None) -> tuple[str, str]:
	ua = (user_agent or "").lower()
	if "ipad" in ua:
		device = "Tablet"
	elif "mobile" in ua or "iphone" in ua or "android" in ua:
		device = "Mobile"
	else:
		device = "Desktop"
	if "edg/" in ua:
		browser = "Edge"
	elif "chrome" in ua and "chromium" not in ua:
		browser = "Chrome"
	elif "safari" in ua and "chrome" not in ua:
		browser = "Safari"
	elif "firefox" in ua:
		browser = "Firefox"
	else:
		browser = "Other"
	return device, browser


@frappe.whitelist()
def get_context() -> dict:
	"""Bootstrap ESS home: profile, today attendance, leave balances, quick links."""
	employee = _require_employee()
	if not employee:
		return {"employee": None, "roles": frappe.get_roles(), "message": _("Admin user — no employee link")}

	emp = frappe.get_doc("Employee", employee)
	frappe.has_permission("Employee", "read", emp, throw=True)

	last_checkin = frappe.db.get_value(
		"Employee Checkin",
		{"employee": employee},
		["name", "log_type", "time", "latitude", "longitude", "device_id"],
		order_by="time desc",
		as_dict=True,
	)
	open_in = None
	if last_checkin and last_checkin.log_type == "IN":
		# No OUT after this IN
		later_out = frappe.db.exists(
			"Employee Checkin",
			{
				"employee": employee,
				"log_type": "OUT",
				"time": [">", last_checkin.time],
			},
		)
		if not later_out:
			open_in = last_checkin

	attendance_today = frappe.db.get_value(
		"Attendance",
		{"employee": employee, "attendance_date": today(), "docstatus": ["<", 2]},
		["name", "status", "working_hours"],
		as_dict=True,
	)

	leave_balances = frappe.db.sql(
		"""
		select leave_type, sum(leaves) as balance
		from `tabLeave Ledger Entry`
		where employee=%s and docstatus=1
			and (is_expired=0 or is_expired is null)
			and (is_lwp=0 or is_lwp is null)
		group by leave_type
		having balance != 0
		""",
		employee,
		as_dict=True,
	)

	payslips = frappe.get_all(
		"Salary Slip",
		filters={"employee": employee, "docstatus": 1},
		fields=["name", "start_date", "end_date", "gross_pay", "net_pay", "status"],
		order_by="end_date desc",
		limit=6,
	)

	consent = frappe.db.exists(
		"Employee Location Consent",
		{"employee": employee, "docstatus": 1, "consent_given": 1},
	)

	return {
		"employee": {
			"name": emp.name,
			"employee_name": emp.employee_name,
			"designation": emp.designation,
			"department": emp.department,
			"company": emp.company,
			"image": emp.image,
			"cell_number": emp.cell_number,
			"company_email": emp.company_email or emp.prefered_email,
			"reports_to": emp.reports_to,
		},
		"status": {
			"checked_in": bool(open_in),
			"last_checkin": open_in or last_checkin,
			"attendance_today": attendance_today,
			"location_consent": bool(consent),
		},
		"leave_balances": leave_balances,
		"payslips": payslips,
		"roles": frappe.get_roles(),
		"server_time": str(now_datetime()),
	}


@frappe.whitelist()
def check_in_out(
	log_type: str,
	latitude: float | None = None,
	longitude: float | None = None,
	address: str | None = None,
	attendance_source: str | None = None,
	skip_geofence: int = 0,
) -> dict:
	"""Create Employee Checkin. Login/logout must never call this automatically."""
	employee = _require_employee()
	if not employee:
		frappe.throw(_("Employee required for attendance"))

	log_type = (log_type or "").upper()
	if log_type not in ("IN", "OUT"):
		frappe.throw(_("log_type must be IN or OUT"))

	ua = frappe.request.headers.get("User-Agent") if getattr(frappe, "request", None) else None
	device, browser = _parse_device(ua)
	source = attendance_source or "ESS Portal"

	# Prevent duplicate open IN / orphan OUT
	last = frappe.db.get_value(
		"Employee Checkin",
		{"employee": employee},
		["name", "log_type", "time"],
		order_by="time desc",
		as_dict=True,
	)
	if log_type == "IN" and last and last.log_type == "IN":
		later_out = frappe.db.exists(
			"Employee Checkin",
			{"employee": employee, "log_type": "OUT", "time": [">", last.time]},
		)
		if not later_out:
			frappe.throw(_("Already checked in at {0}. Check out first.").format(last.time))
	if log_type == "OUT":
		if not last or last.log_type != "IN":
			frappe.throw(_("No open check-in found. Check in first."))
		later_out = frappe.db.exists(
			"Employee Checkin",
			{"employee": employee, "log_type": "OUT", "time": [">", last.time]},
		)
		if later_out:
			frappe.throw(_("Already checked out."))

	check_time = now_datetime()
	# Native HRMS rejects IN/OUT with identical timestamps; nudge OUT by 1s when needed.
	if log_type == "OUT" and last and get_datetime(check_time) <= get_datetime(last.time):
		check_time = get_datetime(last.time) + timedelta(seconds=1)

	doc = frappe.get_doc(
		{
			"doctype": "Employee Checkin",
			"employee": employee,
			"log_type": log_type,
			"time": check_time,
			"device_id": f"ess:{device}:{browser}",
			"latitude": latitude,
			"longitude": longitude,
		}
	)
	# Optional custom fields if installed
	if frappe.get_meta("Employee Checkin").has_field("attendance_source"):
		doc.attendance_source = source
	if frappe.get_meta("Employee Checkin").has_field("device_type"):
		doc.device_type = device
	if frappe.get_meta("Employee Checkin").has_field("browser"):
		doc.browser = browser
	if frappe.get_meta("Employee Checkin").has_field("location_address") and address:
		doc.location_address = address

	if skip_geofence and "HR Admin" in frappe.get_roles():
		# HR override path — still records coords when present
		pass

	doc.insert(ignore_permissions=False)
	working_hours = None
	if log_type == "OUT" and last:
		delta = get_datetime(doc.time) - get_datetime(last.time)
		working_hours = round(delta.total_seconds() / 3600.0, 2)

	return {
		"name": doc.name,
		"log_type": doc.log_type,
		"time": str(doc.time),
		"working_hours": working_hours,
		"device": device,
		"browser": browser,
	}


@frappe.whitelist()
def apply_leave(leave_type: str, from_date: str, to_date: str, description: str | None = None) -> dict:
	employee = _require_employee()
	if not employee:
		frappe.throw(_("Employee required"))
	doc = frappe.get_doc(
		{
			"doctype": "Leave Application",
			"employee": employee,
			"leave_type": leave_type,
			"from_date": from_date,
			"to_date": to_date,
			"description": description or "",
		}
	)
	doc.insert()
	return {"name": doc.name, "status": doc.status}


@frappe.whitelist()
def list_attendance(limit: int = 30) -> list:
	employee = _require_employee()
	if not employee:
		return []
	return frappe.get_all(
		"Attendance",
		filters={"employee": employee, "docstatus": ["<", 2]},
		fields=["name", "attendance_date", "status", "working_hours", "leave_type"],
		order_by="attendance_date desc",
		limit=int(limit),
	)


@frappe.whitelist()
def list_login_history(limit: int = 20) -> list:
	"""Own login history only (never confuses with attendance)."""
	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Login required"), frappe.AuthenticationError)
	filters: dict = {"user": user}
	if "HR Admin" in frappe.get_roles() or "System Manager" in frappe.get_roles():
		employee = frappe.form_dict.get("employee")
		if employee:
			filters = {"employee": employee}
	return frappe.get_all(
		"Employee Login History",
		filters=filters,
		fields=[
			"name",
			"event",
			"timestamp",
			"ip_address",
			"device_type",
			"browser",
			"session_duration_minutes",
			"latitude",
			"longitude",
		],
		order_by="timestamp desc",
		limit=int(limit),
	)


@frappe.whitelist()
def record_login_location(latitude: float, longitude: float, location_label: str | None = None) -> dict:
	"""Attach GPS to the latest Login row for this session — explicit permission only."""
	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Login required"), frappe.AuthenticationError)
	sid = frappe.session.sid
	name = frappe.db.get_value(
		"Employee Login History",
		{"user": user, "event": "Login", "session_id": sid},
		"name",
		order_by="timestamp desc",
	)
	if not name:
		name = frappe.db.get_value(
			"Employee Login History",
			{"user": user, "event": "Login"},
			"name",
			order_by="timestamp desc",
		)
	if not name:
		return {"updated": 0}
	frappe.db.set_value(
		"Employee Login History",
		name,
		{
			"latitude": flt(latitude),
			"longitude": flt(longitude),
			"location_label": location_label,
		},
	)
	return {"updated": 1, "name": name}


@frappe.whitelist()
def submit_attendance_correction(
	log_type: str,
	check_time: str,
	reason: str,
	latitude: float | None = None,
	longitude: float | None = None,
) -> dict:
	employee = _require_employee()
	if not employee:
		frappe.throw(_("Employee required"))
	log_type = (log_type or "IN").upper()
	when = get_datetime(check_time)
	payload = {
		"doctype": "Attendance Correction Request",
		"employee": employee,
		"attendance_date": getdate(when),
		"correction_type": "Missing Punch",
		"reason": reason,
	}
	if log_type == "OUT":
		payload["proposed_out_time"] = when
	else:
		payload["proposed_in_time"] = when
	doc = frappe.get_doc(payload)
	doc.insert()
	return {"name": doc.name, "docstatus": doc.docstatus}


@frappe.whitelist()
def list_policies() -> list[dict]:
	"""Active company policies for the logged-in employee."""
	employee = _require_employee()
	if not employee or not frappe.db.exists("DocType", "Company Policy"):
		return []
	company = frappe.db.get_value("Employee", employee, "company")
	policies = frappe.get_all(
		"Company Policy",
		filters={"company": company, "is_active": 1},
		fields=["name", "policy_title", "policy_type", "version", "effective_from", "requires_acknowledgement"],
		order_by="effective_from desc",
		limit=50,
	)
	acked = set()
	if frappe.db.exists("DocType", "Policy Acknowledgement"):
		acked = set(
			frappe.get_all(
				"Policy Acknowledgement",
				filters={"employee": employee},
				pluck="policy",
			)
		)
	for p in policies:
		p["acknowledged"] = p["name"] in acked
	return policies


@frappe.whitelist()
def acknowledge_policy(policy: str) -> dict:
	employee = _require_employee()
	if not employee:
		frappe.throw(_("Employee required"))
	if not frappe.db.exists("Company Policy", policy):
		frappe.throw(_("Policy not found"))
	doc = frappe.get_doc(
		{
			"doctype": "Policy Acknowledgement",
			"employee": employee,
			"policy": policy,
			"acknowledged_on": now_datetime(),
			"acknowledgement_channel": "ESS",
		}
	)
	doc.insert()
	return {"name": doc.name, "policy": policy}


@frappe.whitelist()
def grant_location_consent(valid_days: int = 365) -> dict:
	"""Employee grants GPS location consent from ESS (creates + submits consent doc)."""
	from frappe.utils import add_days

	employee = _require_employee()
	if not employee:
		frappe.throw(_("Employee required"))
	if not frappe.db.exists("DocType", "Employee Location Consent"):
		frappe.throw(_("Location consent is not available on this site"))

	existing = frappe.db.get_value(
		"Employee Location Consent",
		{"employee": employee, "docstatus": 1, "consent_given": 1},
		["name", "valid_upto"],
		as_dict=True,
	)
	if existing:
		vu = existing.valid_upto
		if not vu or getdate(vu) >= getdate(today()):
			return {"name": existing.name, "already": 1}

	days = max(1, min(int(valid_days or 365), 1095))
	doc = frappe.get_doc(
		{
			"doctype": "Employee Location Consent",
			"employee": employee,
			"consent_given": 1,
			"consent_on": now_datetime(),
			"valid_upto": add_days(today(), days),
			"purpose": "ESS geofenced attendance check-in/out",
		}
	)
	doc.insert()
	doc.submit()
	return {"name": doc.name, "valid_upto": str(doc.valid_upto), "already": 0}


@frappe.whitelist()
def get_help_links() -> dict:
	"""Links for ESS Help tab — works for employees and admin users without Employee link."""
	user = frappe.session.user
	if user in ("Guest",):
		frappe.throw(_("Login required"), frappe.AuthenticationError)
	employee = frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, "name") or ""
	links = [
		{"label": "Onboarding guide", "href": "/hr-help"},
		{"label": "Automystics HR (Desk)", "href": "/app/automystics-hr"},
		{"label": "HR Home", "href": "/hr-home"},
		{"label": "Authorised Work Locations", "href": "/app/authorised-work-location"},
		{"label": "Location Consent", "href": "/app/employee-location-consent"},
		{"label": "Login History", "href": "/app/employee-login-history"},
		{"label": "Employee list", "href": "/app/employee"},
		{"label": "User list", "href": "/app/user"},
	]
	if employee:
		links[1:1] = [
			{"label": "ESS check-in", "href": "/ess#attendance"},
			{"label": "Access / login history", "href": "/ess#access"},
			{"label": "My Employee profile", "href": f"/app/employee/{employee}"},
		]
	return {"employee": employee, "links": links}
