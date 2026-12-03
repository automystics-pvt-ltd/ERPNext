# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Idempotent Custom Fields on native CRM DocTypes (no core forks)."""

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

# Native Opportunity already has competitors (Table MultiSelect → Competitor Detail).
OPPORTUNITY_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_pipeline_section",
		"label": "Automystics Pipeline",
		"fieldtype": "Section Break",
		"insert_after": "sales_stage",
	},
	{
		"fieldname": "custom_decision_makers",
		"label": "Decision Makers / Stakeholders",
		"fieldtype": "Small Text",
		"insert_after": "custom_pipeline_section",
		"description": "Names, titles, and influence notes. Use Contact links where possible.",
	},
	{
		"fieldname": "custom_next_action",
		"label": "Next Action",
		"fieldtype": "Data",
		"insert_after": "custom_decision_makers",
	},
	{
		"fieldname": "custom_next_action_date",
		"label": "Next Action Date",
		"fieldtype": "Date",
		"insert_after": "custom_next_action",
	},
	{
		"fieldname": "custom_column_break_pipeline",
		"fieldtype": "Column Break",
		"insert_after": "custom_next_action_date",
	},
	{
		"fieldname": "custom_estimated_cost",
		"label": "Estimated Delivery Cost",
		"fieldtype": "Currency",
		"insert_after": "custom_column_break_pipeline",
	},
	{
		"fieldname": "custom_win_strategy",
		"label": "Win Strategy",
		"fieldtype": "Small Text",
		"insert_after": "custom_estimated_cost",
	},
	{
		"fieldname": "custom_expected_project_start",
		"label": "Expected Project Start",
		"fieldtype": "Date",
		"insert_after": "custom_win_strategy",
	},
]

CONTRACT_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_sla_section",
		"label": "Automystics SLA & Renewal",
		"fieldtype": "Section Break",
		"insert_after": "end_date",
	},
	{
		"fieldname": "custom_sla_terms",
		"label": "SLA Terms",
		"fieldtype": "Small Text",
		"insert_after": "custom_sla_section",
	},
	{
		"fieldname": "custom_renewal_date",
		"label": "Renewal Date",
		"fieldtype": "Date",
		"insert_after": "custom_sla_terms",
	},
	{
		"fieldname": "custom_column_break_sla",
		"fieldtype": "Column Break",
		"insert_after": "custom_renewal_date",
	},
	{
		"fieldname": "custom_auto_renew",
		"label": "Auto Renew",
		"fieldtype": "Check",
		"insert_after": "custom_column_break_sla",
	},
	{
		"fieldname": "custom_notice_period_days",
		"label": "Notice Period (Days)",
		"fieldtype": "Int",
		"insert_after": "custom_auto_renew",
		"non_negative": 1,
	},
	{
		"fieldname": "custom_linked_opportunity",
		"label": "Linked Opportunity",
		"fieldtype": "Link",
		"options": "Opportunity",
		"insert_after": "custom_notice_period_days",
	},
	{
		"fieldname": "custom_linked_sales_order",
		"label": "Linked Sales Order",
		"fieldtype": "Link",
		"options": "Sales Order",
		"insert_after": "custom_linked_opportunity",
	},
]

PROJECT_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_crm_section",
		"label": "Automystics Commercial Links",
		"fieldtype": "Section Break",
		"insert_after": "sales_order",
	},
	{
		"fieldname": "custom_opportunity",
		"label": "Opportunity",
		"fieldtype": "Link",
		"options": "Opportunity",
		"insert_after": "custom_crm_section",
	},
	{
		"fieldname": "custom_contract",
		"label": "Contract",
		"fieldtype": "Link",
		"options": "Contract",
		"insert_after": "custom_opportunity",
	},
	{
		"fieldname": "custom_lifecycle_section",
		"label": "Automystics Lifecycle",
		"fieldtype": "Section Break",
		"insert_after": "custom_contract",
	},
	{
		"fieldname": "custom_hold_reason",
		"label": "Hold Reason",
		"fieldtype": "Small Text",
		"insert_after": "custom_lifecycle_section",
	},
	{
		"fieldname": "custom_cancel_reason",
		"label": "Cancel Reason",
		"fieldtype": "Small Text",
		"insert_after": "custom_hold_reason",
	},
	{
		"fieldname": "custom_column_break_lifecycle",
		"fieldtype": "Column Break",
		"insert_after": "custom_cancel_reason",
	},
	{
		"fieldname": "custom_closed_on",
		"label": "Closed On",
		"fieldtype": "Date",
		"insert_after": "custom_column_break_lifecycle",
		"read_only": 1,
	},
	{
		"fieldname": "custom_billing_method",
		"label": "Billing Method",
		"fieldtype": "Select",
		"options": "\nFixed Price\nTime & Material\nMilestone\nRetainer",
		"insert_after": "custom_closed_on",
	},
	{
		"fieldname": "custom_delivery_manager",
		"label": "Delivery Manager",
		"fieldtype": "Link",
		"options": "User",
		"insert_after": "custom_billing_method",
	},
]

TASK_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_gates_section",
		"label": "Automystics Acceptance Gates",
		"fieldtype": "Section Break",
		"insert_after": "description",
	},
	{
		"fieldname": "custom_acceptance_criteria",
		"label": "Acceptance Criteria",
		"fieldtype": "Small Text",
		"insert_after": "custom_gates_section",
	},
	{
		"fieldname": "custom_completion_checklist",
		"label": "Completion Checklist",
		"fieldtype": "Small Text",
		"insert_after": "custom_acceptance_criteria",
		"description": "One item per line. Tick off before marking Completed.",
	},
	{
		"fieldname": "custom_column_break_gates",
		"fieldtype": "Column Break",
		"insert_after": "custom_completion_checklist",
	},
	{
		"fieldname": "custom_acceptance_required",
		"label": "Acceptance Required",
		"fieldtype": "Check",
		"insert_after": "custom_column_break_gates",
		"default": "0",
	},
	{
		"fieldname": "custom_acceptance_done",
		"label": "Acceptance Done",
		"fieldtype": "Check",
		"insert_after": "custom_acceptance_required",
		"default": "0",
	},
]

TASK_DEPENDS_ON_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_dependency_type",
		"label": "Dependency Type",
		"fieldtype": "Select",
		"options": "FS\nSS\nFF\nSF",
		"default": "FS",
		"insert_after": "task",
		"description": "FS=Finish-to-Start, SS=Start-to-Start, FF=Finish-to-Finish, SF=Start-to-Finish",
	},
]

SALES_ORDER_CUSTOM_FIELDS = [
	{
		"fieldname": "custom_project_section",
		"label": "Automystics Project",
		"fieldtype": "Section Break",
		"insert_after": "project",
	},
	{
		"fieldname": "custom_project_template",
		"label": "Project Template",
		"fieldtype": "Link",
		"options": "Project Template",
		"insert_after": "custom_project_section",
		"description": "Used when auto-creating Project on submit.",
	},
	{
		"fieldname": "custom_skip_auto_project",
		"label": "Skip Auto Project",
		"fieldtype": "Check",
		"insert_after": "custom_project_template",
		"default": "0",
	},
]


def ensure_lead_custom_fields() -> None:
	_ensure_fields("Lead", LEAD_CUSTOM_FIELDS, fallback_insert_after="status")


def ensure_opportunity_custom_fields() -> None:
	_ensure_fields("Opportunity", OPPORTUNITY_CUSTOM_FIELDS, fallback_insert_after="sales_stage")


def ensure_contract_custom_fields() -> None:
	_ensure_fields("Contract", CONTRACT_CUSTOM_FIELDS, fallback_insert_after="end_date")


def ensure_project_custom_fields() -> None:
	_ensure_fields("Project", PROJECT_CUSTOM_FIELDS, fallback_insert_after="customer")


def ensure_task_custom_fields() -> None:
	_ensure_fields("Task", TASK_CUSTOM_FIELDS, fallback_insert_after="subject")
	_ensure_fields("Task Depends On", TASK_DEPENDS_ON_CUSTOM_FIELDS, fallback_insert_after="task")


def ensure_sales_order_custom_fields() -> None:
	_ensure_fields("Sales Order", SALES_ORDER_CUSTOM_FIELDS, fallback_insert_after="project")


def ensure_all_custom_fields() -> None:
	ensure_lead_custom_fields()
	ensure_opportunity_custom_fields()
	ensure_contract_custom_fields()
	ensure_project_custom_fields()
	ensure_task_custom_fields()
	ensure_sales_order_custom_fields()


def _ensure_fields(doctype: str, specs: list[dict], fallback_insert_after: str) -> None:
	if not frappe.db.exists("DocType", doctype):
		return
	for spec in specs:
		name = f"{doctype}-{spec['fieldname']}"
		if frappe.db.exists("Custom Field", name):
			continue
		payload = {**spec}
		insert_after = payload.get("insert_after")
		if insert_after and not _field_exists(doctype, insert_after):
			payload["insert_after"] = fallback_insert_after
		frappe.get_doc({"doctype": "Custom Field", "dt": doctype, **payload}).insert(
			ignore_permissions=True
		)


def _field_exists(doctype: str, fieldname: str) -> bool:
	if frappe.get_meta(doctype).has_field(fieldname):
		return True
	return bool(frappe.db.exists("Custom Field", {"dt": doctype, "fieldname": fieldname}))
