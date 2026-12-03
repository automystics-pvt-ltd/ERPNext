# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Daily SLA breach + budget variance jobs."""

from __future__ import annotations

import frappe
from frappe.utils import flt, get_datetime, now_datetime


def refresh_issue_sla_breaches() -> None:
	if not frappe.db.exists("DocType", "Issue"):
		return
	if not frappe.db.exists("Custom Field", {"dt": "Issue", "fieldname": "custom_sla_response_by"}):
		return
	now = now_datetime()
	open_issues = frappe.get_all(
		"Issue",
		filters={"status": ["not in", ["Closed", "Resolved"]]},
		fields=["name", "custom_sla_response_by", "custom_sla_resolve_by", "custom_sla_response_breached", "custom_sla_resolve_breached"],
		limit_page_length=500,
	)
	for row in open_issues:
		updates = {}
		if row.custom_sla_response_by and not row.custom_sla_response_breached:
			if get_datetime(row.custom_sla_response_by) < now:
				updates["custom_sla_response_breached"] = 1
		if row.custom_sla_resolve_by and not row.custom_sla_resolve_breached:
			if get_datetime(row.custom_sla_resolve_by) < now:
				updates["custom_sla_resolve_breached"] = 1
		for k, v in updates.items():
			frappe.db.set_value("Issue", row.name, k, v, update_modified=False)
		if updates:
			_notify_once(
				"Issue",
				row.name,
				"SLA Breach",
				f"Issue {row.name} SLA breached: {', '.join(updates.keys())}",
			)


def refresh_budget_variance_alerts() -> None:
	"""Flag projects whose linked Budget appears over alert threshold.

	Uses Budget.accounts total vs Project costing if available; otherwise skips.
	Never invents amounts — only compares stored Budget figures.
	"""
	if not frappe.db.exists("DocType", "Budget"):
		return
	if not frappe.db.exists("Custom Field", {"dt": "Project", "fieldname": "custom_budget"}):
		return
	projects = frappe.get_all(
		"Project",
		filters={"status": ["in", ["Open", "Completed"]], "custom_budget": ["is", "set"]},
		fields=["name", "custom_budget", "custom_budget_alert_pct", "company"],
		limit_page_length=200,
	)
	for p in projects:
		budget_total = _budget_annual_amount(p.custom_budget)
		if budget_total <= 0:
			continue
		# Prefer actual cost from GL Project if Account Dimension used — else skip alert
		consumed = _project_gl_debit(p.name, p.company)
		if consumed is None:
			continue
		threshold = flt(p.custom_budget_alert_pct or 80) / 100.0
		if consumed >= budget_total * threshold:
			_notify_once(
				"Project",
				p.name,
				"Budget Threshold",
				f"Project {p.name} consumed {flt(consumed, 2)} of budget {flt(budget_total, 2)} "
				f"(alert {flt(p.custom_budget_alert_pct or 80)}%).",
			)


def _budget_annual_amount(budget_name: str) -> float:
	rows = frappe.get_all(
		"Budget Account",
		filters={"parent": budget_name},
		fields=["budget_amount"],
	)
	return sum(flt(r.budget_amount) for r in rows)


def _project_gl_debit(project: str, company: str) -> float | None:
	"""Sum absolute debit-credit for GL entries with project; None if no rows."""
	if not frappe.db.exists("DocType", "GL Entry"):
		return None
	# project field on GL Entry
	meta = frappe.get_meta("GL Entry")
	if not meta.has_field("project"):
		return None
	result = frappe.db.sql(
		"""
		select sum(debit) - sum(credit) as bal
		from `tabGL Entry`
		where project=%s and company=%s and is_cancelled=0
		""",
		(project, company),
	)
	if not result or result[0][0] is None:
		return None
	return abs(flt(result[0][0]))


def _notify_once(doctype: str, name: str, subject_prefix: str, message: str) -> None:
	"""Idempotent Notification Log style dedupe via Comment key."""
	key = f"automystics:{subject_prefix}:{doctype}:{name}"
	if frappe.db.exists("Comment", {"reference_doctype": doctype, "reference_name": name, "content": key}):
		return
	frappe.get_doc(
		{
			"doctype": "Comment",
			"comment_type": "Info",
			"reference_doctype": doctype,
			"reference_name": name,
			"content": key,
		}
	).insert(ignore_permissions=True)
	for role in ("Projects Manager", "Finance Manager", "Support Manager"):
		if not frappe.db.exists("Role", role):
			continue
		users = frappe.get_all(
			"Has Role",
			filters={"role": role, "parenttype": "User"},
			pluck="parent",
		)
		for u in users:
			if u in ("Administrator", "Guest"):
				continue
			try:
				frappe.get_doc(
					{
						"doctype": "Notification Log",
						"subject": f"{subject_prefix}: {name}",
						"email_content": message,
						"for_user": u,
						"type": "Alert",
						"document_type": doctype,
						"document_name": name,
					}
				).insert(ignore_permissions=True)
			except Exception:
				pass
