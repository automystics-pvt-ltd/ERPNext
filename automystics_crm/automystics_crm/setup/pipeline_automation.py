# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Pipeline Notifications (Contract expiry, Quotation pending) — idempotent."""

from __future__ import annotations

import frappe


def ensure_pipeline_automation() -> None:
	ensure_contract_expiry_notification()
	ensure_quotation_pending_notification()


def ensure_contract_expiry_notification() -> None:
	if not frappe.db.exists("DocType", "Notification") or not frappe.db.exists("DocType", "Contract"):
		return

	# Prefer custom renewal date when present; fall back to end_date.
	date_field = "custom_renewal_date"
	if not frappe.db.exists("Custom Field", {"dt": "Contract", "fieldname": "custom_renewal_date"}):
		date_field = "end_date"

	_upsert_notification(
		{
			"name": "Automystics Contract Expiry Reminder",
			"subject": "Contract expiring: {{ doc.name }}",
			"event": "Days Before",
			"document_type": "Contract",
			"date_changed": date_field,
			"days_in_advance": 30,
			"message": (
				"<p>Contract <strong>{{ doc.name }}</strong> for {{ doc.party_name }} "
				"reaches expiry/renewal on {{ doc.get('" + date_field + "') }}.</p>"
			),
			"condition": 'doc.docstatus == 1 and doc.status == "Active"',
			"recipients": [
				{"receiver_by_role": "Sales Manager"},
				{"receiver_by_role": "CRM Admin"},
				{"receiver_by_role": "Finance Manager"},
			],
		}
	)

	# Second reminder at 7 days on end_date (always)
	_upsert_notification(
		{
			"name": "Automystics Contract Expiry 7 Days",
			"subject": "Contract ends in 7 days: {{ doc.name }}",
			"event": "Days Before",
			"document_type": "Contract",
			"date_changed": "end_date",
			"days_in_advance": 7,
			"message": (
				"<p>Contract <strong>{{ doc.name }}</strong> end date is {{ doc.end_date }}.</p>"
			),
			"condition": 'doc.docstatus == 1 and doc.status not in ["Cancelled", "Inactive"]',
			"recipients": [
				{"receiver_by_role": "Sales Manager"},
				{"receiver_by_role": "CRM Admin"},
			],
		}
	)


def ensure_quotation_pending_notification() -> None:
	if not frappe.db.exists("DocType", "Notification") or not frappe.db.exists("DocType", "Quotation"):
		return
	if not frappe.db.exists("Custom Field", {"dt": "Quotation", "fieldname": "workflow_state"}) and not (
		frappe.get_meta("Quotation").has_field("workflow_state")
	):
		# Workflow CF may be created in same migrate pass; still seed notification.
		pass

	_upsert_notification(
		{
			"name": "Automystics Quotation Pending Approval",
			"subject": "Quotation pending approval: {{ doc.name }}",
			"event": "Value Change",
			"document_type": "Quotation",
			"value_changed": "workflow_state",
			"message": (
				"<p>Quotation <strong>{{ doc.name }}</strong> is "
				"{{ doc.workflow_state }} (discount {{ doc.additional_discount_percentage or 0 }}%).</p>"
			),
			"condition": 'doc.workflow_state in ["Pending Approval", "Pending Finance Approval"]',
			"recipients": [
				{"receiver_by_role": "Sales Manager"},
				{"receiver_by_role": "Finance Manager"},
			],
			"send_to_all_assignees": 1,
		}
	)


def _upsert_notification(spec: dict) -> None:
	name = spec["name"]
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
