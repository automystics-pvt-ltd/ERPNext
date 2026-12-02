# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.utils import get_datetime, now_datetime


def on_session_creation(login_manager=None) -> None:
	"""Record successful login after Frappe creates the session.

	Never creates attendance / Employee Checkin rows.
	"""
	_record_event("Login")


def on_logout(login_manager=None) -> None:
	_record_event("Logout")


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


def _record_event(event: str) -> None:
	user = frappe.session.user if frappe.session else None
	if not user or user == "Guest":
		return
	try:
		ua = frappe.request.headers.get("User-Agent") if getattr(frappe, "request", None) else None
		device, browser = _parse_device(ua)
		employee = frappe.db.get_value("Employee", {"user_id": user}, "name")
		sid = frappe.session.sid if frappe.session else None
		duration = None
		if event == "Logout" and sid:
			login_ts = frappe.db.get_value(
				"Employee Login History",
				{"user": user, "event": "Login", "session_id": sid},
				"timestamp",
				order_by="timestamp desc",
			)
			if login_ts:
				duration = round((now_datetime() - get_datetime(login_ts)).total_seconds() / 60.0, 1)

		doc = frappe.get_doc(
			{
				"doctype": "Employee Login History",
				"user": user,
				"employee": employee,
				"event": event,
				"timestamp": now_datetime(),
				"ip_address": getattr(frappe.local, "request_ip", None),
				"user_agent": ua,
				"session_id": sid,
				"device_type": device,
				"browser": browser,
				"session_duration_minutes": duration,
			}
		)
		doc.insert(ignore_permissions=True)
		frappe.db.commit()
	except Exception:
		frappe.log_error(title="Employee Login History failed")
