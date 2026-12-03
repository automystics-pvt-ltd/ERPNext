# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Lead validations — duplicate detection and light scoring helpers."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import cint, now_datetime

from automystics_crm.lead_utils import compute_lead_score, digits_only

CLOSED_STATUSES = {"Converted", "Do Not Contact", "Lost Quotation"}


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	_normalize_contact(doc)
	_check_duplicates(doc)
	_ensure_default_score(doc)


def after_insert(doc, method: str | None = None) -> None:
	bump_follow_up_if_missing(doc)
	if doc.meta.has_field("custom_lead_score") and not cint(doc.custom_lead_score):
		doc.db_set("custom_lead_score", compute_lead_score(doc), update_modified=False)


def on_update(doc, method: str | None = None) -> None:
	"""Keep age field fresh when lead is saved."""
	if doc.meta.has_field("custom_lead_age_days") and doc.creation:
		from frappe.utils import date_diff, getdate

		doc.db_set("custom_lead_age_days", max(date_diff(getdate(), getdate(doc.creation)), 0), update_modified=False)


def _normalize_contact(doc) -> None:
	if doc.email_id:
		doc.email_id = doc.email_id.strip().lower()
	for field in ("mobile_no", "phone", "custom_alternate_phone"):
		if doc.meta.has_field(field) and doc.get(field):
			doc.set(field, digits_only(doc.get(field)) or doc.get(field))


def _ensure_default_score(doc) -> None:
	if not doc.meta.has_field("custom_lead_score"):
		return
	if cint(doc.custom_lead_score):
		return
	doc.custom_lead_score = compute_lead_score(doc)


def _check_duplicates(doc) -> None:
	if getattr(frappe.flags, "ignore_lead_duplicates", False):
		return
	if doc.meta.has_field("custom_allow_duplicate") and cint(doc.get("custom_allow_duplicate")):
		if "System Manager" in frappe.get_roles() or "CRM Admin" in frappe.get_roles() or frappe.session.user == "Administrator":
			return
		frappe.throw(_("Only System Manager or CRM Admin can allow duplicate leads."), frappe.PermissionError)

	matches: list[str] = []
	if doc.email_id:
		matches.extend(_find_leads({"email_id": doc.email_id}, doc.name))
	mobile = digits_only(doc.get("mobile_no") or "")
	if mobile and len(mobile) >= 8:
		# Compare normalized stored values; also try raw for legacy rows.
		for other in frappe.get_all(
			"Lead",
			filters={"name": ["!=", doc.name], "status": ["not in", list(CLOSED_STATUSES)]},
			fields=["name", "mobile_no", "phone", "lead_name", "status"],
			limit_page_length=200,
		):
			other_mobile = digits_only(other.mobile_no or "")
			other_phone = digits_only(other.phone or "")
			if mobile and mobile in {other_mobile, other_phone}:
				matches.append(f"{other.name} ({other.lead_name or other.status})")

	# Deduplicate message lines
	uniq = sorted(set(matches))
	if uniq:
		frappe.throw(
			_("Possible duplicate Lead(s) found: {0}. Set Allow Duplicate Contact (CRM Admin) or merge manually.").format(
				", ".join(uniq[:10])
			),
			title=_("Duplicate Lead"),
		)


def _find_leads(filters: dict, exclude_name: str | None) -> list[str]:
	filters = {**filters, "status": ["not in", list(CLOSED_STATUSES)]}
	if exclude_name:
		filters["name"] = ["!=", exclude_name]
	rows = frappe.get_all("Lead", filters=filters, fields=["name", "lead_name", "status"], limit_page_length=10)
	return [f"{r.name} ({r.lead_name or r.status})" for r in rows]


def bump_follow_up_if_missing(doc) -> None:
	"""Set a default next follow-up 1 day out for new open leads."""
	if not doc.meta.has_field("custom_next_follow_up"):
		return
	if doc.custom_next_follow_up:
		return
	if doc.status in CLOSED_STATUSES:
		return
	from frappe.utils import add_to_date

	doc.db_set("custom_next_follow_up", add_to_date(now_datetime(), days=1), update_modified=False)
