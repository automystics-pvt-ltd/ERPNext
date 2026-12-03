# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Public website lead intake — rate-limited, honeypot-protected."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import cint, now_datetime

from automystics_crm.setup.lead_automation import UTM_SOURCE_WEBSITE


@frappe.whitelist(allow_guest=True)
def create_website_lead(
	first_name: str | None = None,
	last_name: str | None = None,
	email_id: str | None = None,
	mobile_no: str | None = None,
	company_name: str | None = None,
	requirement: str | None = None,
	utm_source: str | None = None,
	utm_medium: str | None = None,
	utm_campaign: str | None = None,
	website: str | None = None,
	honeypot: str | None = None,
) -> dict:
	"""Create a Lead from a website form.

	`honeypot` must be empty (bots fill hidden fields). Rate-limited per IP.
	Does not create Opportunity / Quotation.
	"""
	if honeypot:
		# Silent success for bots
		return {"ok": True, "name": None}

	_rate_limit()

	first_name = (first_name or "").strip()
	email_id = (email_id or "").strip().lower()
	if not first_name or not email_id:
		frappe.throw(_("First name and email are required."), frappe.ValidationError)

	lead = frappe.new_doc("Lead")
	lead.first_name = first_name
	if last_name:
		lead.last_name = last_name.strip()
	lead.email_id = email_id
	if mobile_no:
		lead.mobile_no = mobile_no.strip()
	if company_name:
		lead.company_name = company_name.strip()
	if website:
		lead.website = website.strip()
	if lead.meta.has_field("custom_requirement") and requirement:
		lead.custom_requirement = requirement.strip()
	if lead.meta.has_field("custom_priority"):
		lead.custom_priority = "Medium"
	if lead.meta.has_field("custom_next_follow_up"):
		from frappe.utils import add_to_date

		lead.custom_next_follow_up = add_to_date(now_datetime(), days=1)

	# UTM — Link masters (name or slug)
	from automystics_crm.setup.lead_automation import ensure_utm_source

	ensure_utm_source()
	source_name = _resolve_utm("UTM Source", utm_source or UTM_SOURCE_WEBSITE, slug_fallback="website-enquiry")
	if lead.meta.has_field("utm_source") and source_name:
		lead.utm_source = source_name
	if utm_medium and lead.meta.has_field("utm_medium"):
		medium_name = _resolve_utm("UTM Medium", utm_medium)
		if medium_name:
			lead.utm_medium = medium_name
	if utm_campaign and lead.meta.has_field("utm_campaign"):
		campaign_name = _resolve_utm("UTM Campaign", utm_campaign)
		if campaign_name:
			lead.utm_campaign = campaign_name

	if lead.meta.has_field("status"):
		lead.status = "Lead"

	lead.insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": True, "name": lead.name}


def _resolve_utm(doctype: str, value: str, slug_fallback: str | None = None) -> str | None:
	value = (value or "").strip()
	if not value or not frappe.db.exists("DocType", doctype):
		return None
	if frappe.db.exists(doctype, value):
		return value
	if frappe.get_meta(doctype).has_field("slug"):
		found = frappe.db.get_value(doctype, {"slug": value}, "name")
		if found:
			return found
		if slug_fallback:
			found = frappe.db.get_value(doctype, {"slug": slug_fallback}, "name")
			if found:
				return found
	return None


def _rate_limit() -> None:
	ip = frappe.local.request_ip if hasattr(frappe.local, "request_ip") else None
	if not ip and getattr(frappe.local, "request", None):
		ip = frappe.request.headers.get("X-Forwarded-For", frappe.request.remote_addr)
		if ip and "," in ip:
			ip = ip.split(",")[0].strip()
	ip = ip or "unknown"
	key = f"automystics_crm:lead_intake:{ip}"
	count = cint(frappe.cache().get_value(key) or 0)
	if count >= 10:
		frappe.throw(_("Too many lead submissions. Please try again later."), frappe.ValidationError)
	frappe.cache().set_value(key, count + 1, expires_in_sec=3600)
