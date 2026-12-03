# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Lead Web Form, Assignment Rule, Notifications, UTM visibility — idempotent."""

from __future__ import annotations

import frappe
from frappe.utils import cint

WEB_FORM_NAME = "website-enquiry"
ASSIGNMENT_RULE_NAME = "Automystics Lead Round Robin"
UTM_SOURCE_WEBSITE = "Website Enquiry"


def ensure_lead_automation() -> None:
	ensure_utm_source()
	ensure_utm_visible()
	ensure_lead_web_form()
	ensure_lead_assignment_rule()
	ensure_lead_notifications()


def ensure_utm_source() -> None:
	if not frappe.db.exists("DocType", "UTM Source"):
		return
	# Match by name or slug
	if frappe.db.exists("UTM Source", UTM_SOURCE_WEBSITE):
		return
	if frappe.db.exists("UTM Source", {"slug": "website-enquiry"}):
		return
	doc = frappe.new_doc("UTM Source")
	if doc.meta.has_field("slug"):
		doc.slug = "website-enquiry"
	if doc.meta.has_field("description"):
		doc.description = UTM_SOURCE_WEBSITE
	doc.insert(ignore_permissions=True, set_name=UTM_SOURCE_WEBSITE)


def ensure_utm_visible() -> None:
	"""Unhide Lead UTM analytics section if a Property Setter hid it."""
	if not frappe.db.exists("DocType", "Property Setter"):
		return
	for name in frappe.get_all(
		"Property Setter",
		filters={"doc_type": "Lead", "field_name": "utm_analytics_section", "property": "hidden"},
		pluck="name",
	):
		frappe.db.set_value("Property Setter", name, "value", "0")


def ensure_lead_web_form() -> None:
	if not frappe.db.exists("DocType", "Web Form"):
		return

	utm_name = frappe.db.get_value("UTM Source", {"slug": "website-enquiry"}, "name") if frappe.db.exists(
		"DocType", "UTM Source"
	) else None
	if not utm_name and frappe.db.exists("UTM Source", UTM_SOURCE_WEBSITE):
		utm_name = UTM_SOURCE_WEBSITE

	fields = [
		{"fieldname": "first_name", "fieldtype": "Data", "label": "First Name", "reqd": 1},
		{"fieldname": "last_name", "fieldtype": "Data", "label": "Last Name", "reqd": 0},
		{"fieldname": "email_id", "fieldtype": "Data", "label": "Email", "reqd": 1, "options": "Email"},
		{"fieldname": "mobile_no", "fieldtype": "Data", "label": "Mobile", "reqd": 0},
		{"fieldname": "company_name", "fieldtype": "Data", "label": "Organization", "reqd": 0},
		{"fieldname": "custom_requirement", "fieldtype": "Text", "label": "Requirement", "reqd": 0},
	]
	if utm_name:
		fields.append(
			{
				"fieldname": "utm_source",
				"fieldtype": "Link",
				"options": "UTM Source",
				"label": "Source",
				"reqd": 0,
				"hidden": 1,
				"default": utm_name,
			}
		)

	if frappe.db.exists("Web Form", WEB_FORM_NAME):
		doc = frappe.get_doc("Web Form", WEB_FORM_NAME)
		doc.published = 1
		doc.login_required = 0
		doc.doc_type = "Lead"
		doc.route = "lead-enquiry"
		doc.title = "Website Enquiry"
		doc.set("web_form_fields", [])
		for f in fields:
			if f["fieldname"].startswith("custom_") and not frappe.db.exists(
				"Custom Field", {"dt": "Lead", "fieldname": f["fieldname"]}
			):
				continue
			if not frappe.get_meta("Lead").has_field(f["fieldname"]) and not f["fieldname"].startswith("custom_"):
				# Allow custom_ after CF ensure; skip unknown native
				if not frappe.db.exists("Custom Field", {"dt": "Lead", "fieldname": f["fieldname"]}):
					continue
			doc.append("web_form_fields", f)
		doc.save(ignore_permissions=True)
		return

	doc = frappe.get_doc(
		{
			"doctype": "Web Form",
			"title": "Website Enquiry",
			"route": "lead-enquiry",
			"doc_type": "Lead",
			"published": 1,
			"login_required": 0,
			"allow_comments": 0,
			"module": "Automystics CRM" if frappe.db.exists("Module Def", "Automystics CRM") else "CRM",
			"success_message": "Thank you. Our team will contact you shortly.",
			"web_form_fields": [],
		}
	)
	if doc.meta.has_field("is_standard"):
		doc.is_standard = 0
	for f in fields:
		doc.append("web_form_fields", f)
	doc.insert(ignore_permissions=True)


def _sales_user_emails() -> list[str]:
	users = set()
	for role in ("Sales User", "Sales Manager", "CRM Admin"):
		for u in frappe.get_all(
			"Has Role",
			filters={"role": role, "parenttype": "User"},
			pluck="parent",
		):
			if u in ("Administrator", "Guest"):
				continue
			enabled = frappe.db.get_value("User", u, "enabled")
			if cint(enabled):
				users.add(u)
	return sorted(users)


def ensure_lead_assignment_rule() -> None:
	if not frappe.db.exists("DocType", "Assignment Rule"):
		return

	users = _sales_user_emails()
	disabled = 0 if users else 1
	# Always include Administrator so the rule document is valid; disable if only that fallback.
	rule_users = users or ["Administrator"]
	if rule_users == ["Administrator"]:
		disabled = 1

	payload_users = [{"user": u} for u in rule_users]

	if frappe.db.exists("Assignment Rule", ASSIGNMENT_RULE_NAME):
		doc = frappe.get_doc("Assignment Rule", ASSIGNMENT_RULE_NAME)
		doc.disabled = disabled
		doc.document_type = "Lead"
		doc.rule = "Round Robin"
		doc.assign_condition = 'doc.status not in ["Converted", "Do Not Contact"]'
		doc.priority = doc.priority or 1
		doc.set("users", [])
		for row in payload_users:
			doc.append("users", row)
		# Ensure weekdays exist
		if hasattr(doc, "assignment_days") and not doc.assignment_days:
			for day in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
				doc.append("assignment_days", {"day": day})
		doc.save(ignore_permissions=True)
		return

	doc = frappe.get_doc(
		{
			"doctype": "Assignment Rule",
			"name": ASSIGNMENT_RULE_NAME,
			"document_type": "Lead",
			"rule": "Round Robin",
			"priority": 1,
			"disabled": disabled,
			"description": "Automystics: round-robin open Leads to Sales Users",
			"assign_condition": 'doc.status not in ["Converted", "Do Not Contact"]',
			"users": payload_users,
			"assignment_days": [{"day": d} for d in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")],
		}
	)
	doc.insert(ignore_permissions=True)


def ensure_lead_notifications() -> None:
	if not frappe.db.exists("DocType", "Notification"):
		return

	specs = [
		{
			"name": "Automystics New Lead Alert",
			"subject": "New Lead: {{ doc.lead_name or doc.name }}",
			"event": "New",
			"document_type": "Lead",
			"message": "<p>New Lead <strong>{{ doc.name }}</strong> — {{ doc.lead_name }} ({{ doc.email_id }}).</p>",
			"recipients": [
				{"receiver_by_role": "Sales Manager"},
				{"receiver_by_role": "CRM Admin"},
			],
		},
		{
			"name": "Automystics Lead Owner Alert",
			"subject": "Lead assigned: {{ doc.lead_name or doc.name }}",
			"event": "Value Change",
			"document_type": "Lead",
			"value_changed": "lead_owner",
			"message": "<p>Lead <strong>{{ doc.name }}</strong> owner is now {{ doc.lead_owner }}.</p>",
			"recipients": [{"receiver_by_role": "Sales Manager"}],
			"send_to_all_assignees": 1,
		},
		{
			"name": "Automystics Lead Follow Up Due",
			"subject": "Follow-up due: {{ doc.lead_name or doc.name }}",
			"event": "Days After",
			"document_type": "Lead",
			"date_changed": "custom_next_follow_up",
			"days_in_advance": 0,
			"message": "<p>Follow-up is due for Lead <strong>{{ doc.name }}</strong>.</p>",
			"recipients": [{"receiver_by_role": "Sales User"}],
			"send_to_all_assignees": 1,
			"condition": 'doc.status not in ["Converted", "Do Not Contact"]',
		},
	]

	for spec in specs:
		_upsert_notification(spec)


def _upsert_notification(spec: dict) -> None:
	name = spec["name"]
	# Skip date-based notification until custom field exists
	if spec.get("date_changed") == "custom_next_follow_up":
		if not frappe.db.exists("Custom Field", {"dt": "Lead", "fieldname": "custom_next_follow_up"}):
			return

	recipients = spec.pop("recipients", [])
	send_to_all = spec.pop("send_to_all_assignees", 0)
	condition = spec.pop("condition", None)

	if frappe.db.exists("Notification", name):
		doc = frappe.get_doc("Notification", name)
		for k, v in spec.items():
			if k == "name":
				continue
			if doc.meta.has_field(k):
				doc.set(k, v)
		doc.enabled = 1
		if doc.meta.has_field("channel"):
			doc.channel = "Email"
		if doc.meta.has_field("send_system_notification"):
			doc.send_system_notification = 1
		if doc.meta.has_field("send_to_all_assignees"):
			doc.send_to_all_assignees = send_to_all
		if condition and doc.meta.has_field("condition"):
			doc.condition = condition
		doc.set("recipients", [])
		for r in recipients:
			if r.get("receiver_by_role") and not frappe.db.exists("Role", r["receiver_by_role"]):
				continue
			doc.append("recipients", r)
		doc.save(ignore_permissions=True)
		return

	payload = {
		"doctype": "Notification",
		"name": name,
		"enabled": 1,
		"channel": "Email",
		"send_system_notification": 1,
		"send_to_all_assignees": send_to_all,
		**{k: v for k, v in spec.items() if k != "name"},
	}
	if condition:
		payload["condition"] = condition
	doc = frappe.get_doc(payload)
	for r in recipients:
		if r.get("receiver_by_role") and not frappe.db.exists("Role", r["receiver_by_role"]):
			continue
		doc.append("recipients", r)
	doc.insert(ignore_permissions=True)
