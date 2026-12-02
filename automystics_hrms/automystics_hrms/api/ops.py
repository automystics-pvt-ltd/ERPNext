# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Operational monitoring for HR/payroll jobs and integrations."""

from __future__ import annotations

import frappe
from frappe.utils import add_days, now_datetime, nowdate


@frappe.whitelist()
def get_ops_status() -> dict:
	"""Return operational health for HR admins (server-side role gated)."""
	roles = set(frappe.get_roles())
	if not roles.intersection({"System Manager", "HR Admin", "Payroll Admin", "Super Admin"}):
		frappe.throw("Not permitted", frappe.PermissionError)

	return {
		"generated_at": now_datetime(),
		"failed_jobs": _failed_jobs(),
		"email_queue_failures": _email_failures(),
		"integration_issues": _integration_issues(),
		"attendance_exceptions": _attendance_exceptions_summary(),
		"payroll_exceptions": _payroll_exceptions(),
		"open_error_logs": _open_error_logs(),
	}


def _failed_jobs() -> list[dict]:
	# RQ failed registry via Frappe helpers when available
	try:
		from frappe.utils.background_jobs import get_redis_conn
		from rq.registry import FailedJobRegistry
		from rq import Queue

		conn = get_redis_conn()
		out = []
		for qname in ("default", "short", "long"):
			try:
				q = Queue(qname, connection=conn)
				reg = FailedJobRegistry(queue=q)
				for job_id in reg.get_job_ids()[:20]:
					out.append({"queue": qname, "job_id": job_id})
			except Exception:
				continue
		return out
	except Exception as exc:
		return [{"error": str(exc)}]


def _email_failures() -> list[dict]:
	if not frappe.db.exists("DocType", "Email Queue"):
		return []
	return frappe.get_all(
		"Email Queue",
		filters={"status": "Error"},
		fields=["name", "sender", "message", "creation"],
		order_by="creation desc",
		limit=20,
	)


def _integration_issues() -> list[dict]:
	if not frappe.db.exists("DocType", "HR Integration Registry"):
		return []
	return frappe.get_all(
		"HR Integration Registry",
		filters={"status": ["in", ["Failed", "Degraded", "Not Configured"]]},
		fields=["name", "integration_type", "status", "last_error", "requires_credentials"],
		limit=50,
	)


def _attendance_exceptions_summary() -> dict:
	"""Counts for missing punches / unresolved IN without OUT (last 7 days)."""
	since = add_days(nowdate(), -7)
	employees = frappe.get_all("Employee", filters={"status": "Active"}, pluck="name")
	missing_out = 0
	for emp in employees:
		last = frappe.db.get_value(
			"Employee Checkin",
			{"employee": emp, "time": [">=", since]},
			["log_type", "time"],
			order_by="time desc",
			as_dict=True,
		)
		if last and last.log_type == "IN":
			missing_out += 1
	corrections_open = 0
	if frappe.db.exists("DocType", "Attendance Correction Request"):
		corrections_open = frappe.db.count(
			"Attendance Correction Request", {"docstatus": 0}
		)
	return {
		"active_employees": len(employees),
		"open_missing_checkout": missing_out,
		"open_correction_requests": corrections_open,
	}


def _payroll_exceptions() -> list[dict]:
	rows = []
	# Draft payroll entries older than 3 days
	if frappe.db.exists("DocType", "Payroll Entry"):
		stale = frappe.get_all(
			"Payroll Entry",
			filters={"docstatus": 0, "modified": ["<", add_days(now_datetime(), -3)]},
			fields=["name", "company", "start_date", "end_date", "modified"],
			limit=20,
		)
		for r in stale:
			r["issue"] = "Stale draft Payroll Entry"
			rows.append(r)
	return rows


def _open_error_logs() -> list[dict]:
	if not frappe.db.exists("DocType", "Error Log"):
		return []
	try:
		return frappe.get_all(
			"Error Log",
			fields=["name", "method", "creation"],
			order_by="creation desc",
			limit=10,
		)
	except Exception as exc:
		return [{"error": f"Error Log table unavailable: {exc}"}]
