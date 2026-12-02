# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

from __future__ import annotations

import frappe
from frappe.utils import now_datetime


def on_session_creation(login_manager=None) -> None:
	"""Record successful login after Frappe creates the session."""
	_record_event("Login")


def on_logout(login_manager=None) -> None:
	_record_event("Logout")


def _record_event(event: str) -> None:
	user = frappe.session.user if frappe.session else None
	if not user or user in {"Guest", "Administrator"}:
		# Still record Administrator for audit completeness
		if user != "Administrator":
			return
	try:
		employee = frappe.db.get_value("Employee", {"user_id": user}, "name")
		doc = frappe.get_doc(
			{
				"doctype": "Employee Login History",
				"user": user,
				"employee": employee,
				"event": event,
				"timestamp": now_datetime(),
				"ip_address": getattr(frappe.local, "request_ip", None),
				"user_agent": (
					frappe.request.headers.get("User-Agent") if getattr(frappe, "request", None) else None
				),
				"session_id": frappe.session.sid if frappe.session else None,
			}
		)
		doc.insert(ignore_permissions=True)
		frappe.db.commit()
	except Exception:
		frappe.log_error(title="Employee Login History failed")
