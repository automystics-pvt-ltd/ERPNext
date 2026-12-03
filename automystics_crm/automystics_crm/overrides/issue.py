# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Issue SLA due timestamps from priority (simple defaults)."""

from __future__ import annotations

import frappe
from frappe.utils import add_to_date, now_datetime

# Hours to first response / resolution by Issue Priority name (fallback Medium)
SLA_HOURS = {
	"Urgent": (2, 8),
	"High": (4, 24),
	"Medium": (8, 72),
	"Low": (24, 120),
}


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_ensure_sla_deadlines(doc)


def _ensure_sla_deadlines(doc) -> None:
	if not doc.meta.has_field("custom_sla_response_by"):
		return
	if doc.custom_sla_response_by and doc.custom_sla_resolve_by:
		return
	priority = None
	if doc.get("priority"):
		# Priority may be Link to Issue Priority
		priority = doc.priority
		if frappe.db.exists("Issue Priority", doc.priority):
			priority = frappe.db.get_value("Issue Priority", doc.priority, "name") or doc.priority
	resp_h, res_h = SLA_HOURS.get(str(priority), SLA_HOURS["Medium"])
	base = now_datetime()
	if not doc.custom_sla_response_by:
		doc.custom_sla_response_by = add_to_date(base, hours=resp_h)
	if not doc.custom_sla_resolve_by:
		doc.custom_sla_resolve_by = add_to_date(base, hours=res_h)
