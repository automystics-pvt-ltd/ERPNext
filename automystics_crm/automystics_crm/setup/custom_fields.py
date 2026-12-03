# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent Custom Fields on native Lead (no core forks)."""

from __future__ import annotations

import frappe

LEAD_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_crm_section",
		"label": "Automystics CRM",
		"fieldtype": "Section Break",
		"insert_after": "qualification_status",
	},
	{
		"fieldname": "custom_lead_score",
		"label": "Lead Score",
		"fieldtype": "Int",
		"insert_after": "custom_crm_section",
		"non_negative": 1,
	},
	{
		"fieldname": "custom_priority",
		"label": "Priority",
		"fieldtype": "Select",
		"options": "\nLow\nMedium\nHigh\nUrgent",
		"insert_after": "custom_lead_score",
		"default": "Medium",
	},
	{
		"fieldname": "custom_next_follow_up",
		"label": "Next Follow Up",
		"fieldtype": "Datetime",
		"insert_after": "custom_priority",
	},
	{
		"fieldname": "custom_column_break_crm",
		"fieldtype": "Column Break",
		"insert_after": "custom_next_follow_up",
	},
	{
		"fieldname": "custom_estimated_value",
		"label": "Estimated Opportunity Value",
		"fieldtype": "Currency",
		"insert_after": "custom_column_break_crm",
	},
	{
		"fieldname": "custom_expected_purchase_date",
		"label": "Expected Purchase Date",
		"fieldtype": "Date",
		"insert_after": "custom_estimated_value",
	},
	{
		"fieldname": "custom_lead_age_days",
		"label": "Lead Age (Days)",
		"fieldtype": "Int",
		"insert_after": "custom_expected_purchase_date",
		"read_only": 1,
	},
	{
		"fieldname": "custom_alternate_phone",
		"label": "Alternate Phone",
		"fieldtype": "Data",
		"insert_after": "phone",
	},
	{
		"fieldname": "custom_requirement",
		"label": "Requirement Description",
		"fieldtype": "Small Text",
		"insert_after": "custom_crm_section",
	},
	{
		"fieldname": "custom_qualification_notes",
		"label": "Qualification Notes",
		"fieldtype": "Small Text",
		"insert_after": "custom_requirement",
	},
	{
		"fieldname": "custom_allow_duplicate",
		"label": "Allow Duplicate Contact",
		"fieldtype": "Check",
		"insert_after": "custom_qualification_notes",
		"description": "System Manager / CRM Admin only — bypass email/phone duplicate block.",
	},
]


def ensure_lead_custom_fields() -> None:
	if not frappe.db.exists("DocType", "Lead"):
		return
	for spec in LEAD_CUSTOM_FIELDS:
		name = f"Lead-{spec['fieldname']}"
		if frappe.db.exists("Custom Field", name):
			continue
		# Skip insert_after targets that do not exist yet (ordering still works on remigrate).
		insert_after = spec.get("insert_after")
		if insert_after and not _field_exists("Lead", insert_after):
			spec = {**spec, "insert_after": "status"}
		frappe.get_doc({"doctype": "Custom Field", "dt": "Lead", **spec}).insert(ignore_permissions=True)


def _field_exists(doctype: str, fieldname: str) -> bool:
	if frappe.get_meta(doctype).has_field(fieldname):
		return True
	return bool(frappe.db.exists("Custom Field", {"dt": doctype, "fieldname": fieldname}))
