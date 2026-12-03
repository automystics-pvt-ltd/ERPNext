# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Custom Fields for Phases 6–9 (Issue SLA, MR project, Budget link, Timesheet billable)."""

from __future__ import annotations

from automystics_crm.setup.custom_fields import _ensure_fields

ISSUE_SLA_FIELDS = [
	{
		"fieldname": "custom_sla_section",
		"label": "Automystics SLA",
		"fieldtype": "Section Break",
		"insert_after": "priority",
	},
	{
		"fieldname": "custom_sla_response_by",
		"label": "SLA Response By",
		"fieldtype": "Datetime",
		"insert_after": "custom_sla_section",
	},
	{
		"fieldname": "custom_sla_resolve_by",
		"label": "SLA Resolve By",
		"fieldtype": "Datetime",
		"insert_after": "custom_sla_response_by",
	},
	{
		"fieldname": "custom_column_break_sla",
		"fieldtype": "Column Break",
		"insert_after": "custom_sla_resolve_by",
	},
	{
		"fieldname": "custom_sla_response_breached",
		"label": "Response Breached",
		"fieldtype": "Check",
		"insert_after": "custom_column_break_sla",
		"read_only": 1,
		"default": "0",
	},
	{
		"fieldname": "custom_sla_resolve_breached",
		"label": "Resolve Breached",
		"fieldtype": "Check",
		"insert_after": "custom_sla_response_breached",
		"read_only": 1,
		"default": "0",
	},
]

PROJECT_BUDGET_FIELDS = [
	{
		"fieldname": "custom_budget",
		"label": "Budget",
		"fieldtype": "Link",
		"options": "Budget",
		"insert_after": "cost_center",
	},
	{
		"fieldname": "custom_budget_alert_pct",
		"label": "Budget Alert %",
		"fieldtype": "Percent",
		"default": "80",
		"insert_after": "custom_budget",
		"description": "Notify when consumed cost reaches this % of budget.",
	},
]

MR_PROJECT_FIELDS = [
	{
		"fieldname": "custom_project",
		"label": "Project",
		"fieldtype": "Link",
		"options": "Project",
		"insert_after": "company",
		"in_standard_filter": 1,
	},
]

TIMESHEET_FIELDS = [
	{
		"fieldname": "custom_billable_approved",
		"label": "Billable Approved",
		"fieldtype": "Check",
		"insert_after": "status",
		"read_only": 1,
		"default": "0",
		"description": "Set when Timesheet is Approved via Automystics workflow.",
	},
]


def ensure_phase6_13_fields() -> None:
	_ensure_fields("Issue", ISSUE_SLA_FIELDS, fallback_insert_after="subject")
	_ensure_fields("Project", PROJECT_BUDGET_FIELDS, fallback_insert_after="company")
	if not _native_has("Material Request", "project"):
		_ensure_fields("Material Request", MR_PROJECT_FIELDS, fallback_insert_after="company")
	_ensure_fields("Timesheet", TIMESHEET_FIELDS, fallback_insert_after="status")


def _native_has(doctype: str, fieldname: str) -> bool:
	import frappe

	if not frappe.db.exists("DocType", doctype):
		return False
	return frappe.get_meta(doctype).has_field(fieldname)
