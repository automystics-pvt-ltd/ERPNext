# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Daily CRM maintenance — lead aging, score refresh, follow-up ToDos."""

from __future__ import annotations

import frappe
from frappe.utils import date_diff, get_datetime, getdate, now_datetime

from automystics_crm.lead_utils import compute_lead_score
from automystics_crm.overrides.lead import CLOSED_STATUSES


def refresh_lead_aging_and_scores() -> None:
	if not frappe.db.exists("DocType", "Lead"):
		return
	if not frappe.db.exists("Custom Field", {"dt": "Lead", "fieldname": "custom_lead_age_days"}):
		return

	leads = frappe.get_all(
		"Lead",
		filters={"status": ["not in", list(CLOSED_STATUSES)]},
		fields=[
			"name",
			"creation",
			"email_id",
			"mobile_no",
			"phone",
			"company_name",
			"qualification_status",
			"status",
			"custom_lead_score",
			"custom_priority",
			"custom_estimated_value",
			"custom_next_follow_up",
			"lead_owner",
			"lead_name",
		],
		limit_page_length=2000,
	)
	today = getdate()
	now = now_datetime()
	for row in leads:
		age = max(date_diff(today, getdate(row.creation)), 0)
		score = compute_lead_score(frappe._dict(row))
		# Mild aging penalty after 14 days still open
		if age > 14:
			score = max(score - min(age - 14, 20), 0)
		frappe.db.set_value(
			"Lead",
			row.name,
			{"custom_lead_age_days": age, "custom_lead_score": score},
			update_modified=False,
		)
		_ensure_follow_up_todo(row, now)


def _ensure_follow_up_todo(row, now) -> None:
	if not row.custom_next_follow_up:
		return
	due = get_datetime(row.custom_next_follow_up)
	if due > now:
		return
	owner = row.lead_owner or "Administrator"
	existing = frappe.db.exists(
		"ToDo",
		{
			"reference_type": "Lead",
			"reference_name": row.name,
			"status": "Open",
			"description": ["like", "%Follow-up due%"],
		},
	)
	if existing:
		return
	todo = frappe.get_doc(
		{
			"doctype": "ToDo",
			"allocated_to": owner if frappe.db.exists("User", owner) else "Administrator",
			"description": f"Follow-up due for Lead {row.name} ({row.lead_name or ''})",
			"reference_type": "Lead",
			"reference_name": row.name,
			"status": "Open",
			"priority": "Medium",
			"date": getdate(due),
		}
	)
	todo.insert(ignore_permissions=True)
