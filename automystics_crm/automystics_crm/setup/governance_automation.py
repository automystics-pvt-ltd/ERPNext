# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""SLA / budget / deliverable notifications (idempotent)."""

from __future__ import annotations

import frappe

from automystics_crm.setup.pipeline_automation import _upsert_notification


def ensure_governance_automation() -> None:
	if not frappe.db.exists("DocType", "Notification"):
		return

	if frappe.db.exists("Custom Field", {"dt": "Issue", "fieldname": "custom_sla_response_breached"}):
		_upsert_notification(
			{
				"name": "Automystics Issue SLA Response Breach",
				"subject": "SLA response breached: {{ doc.name }}",
				"event": "Value Change",
				"document_type": "Issue",
				"value_changed": "custom_sla_response_breached",
				"message": "<p>Issue <strong>{{ doc.name }}</strong> missed response SLA.</p>",
				"condition": "doc.custom_sla_response_breached",
				"recipients": [
					{"receiver_by_role": "Support Manager"},
					{"receiver_by_role": "Projects Manager"},
				],
			}
		)
		_upsert_notification(
			{
				"name": "Automystics Issue SLA Resolve Breach",
				"subject": "SLA resolve breached: {{ doc.name }}",
				"event": "Value Change",
				"document_type": "Issue",
				"value_changed": "custom_sla_resolve_breached",
				"message": "<p>Issue <strong>{{ doc.name }}</strong> missed resolve SLA.</p>",
				"condition": "doc.custom_sla_resolve_breached",
				"recipients": [
					{"receiver_by_role": "Support Manager"},
					{"receiver_by_role": "Project Director"},
				],
			}
		)

	if frappe.db.exists("DocType", "Project Change Request"):
		_upsert_notification(
			{
				"name": "Automystics Change Request Pending",
				"subject": "Change request pending: {{ doc.name }}",
				"event": "Value Change",
				"document_type": "Project Change Request",
				"value_changed": "workflow_state",
				"message": "<p>PCR <strong>{{ doc.name }}</strong> is {{ doc.workflow_state }}.</p>",
				"condition": 'doc.workflow_state in ["Pending Approval", "Pending Finance Approval"]',
				"recipients": [
					{"receiver_by_role": "Projects Manager"},
					{"receiver_by_role": "Finance Manager"},
				],
			}
		)

	if frappe.db.exists("DocType", "Timesheet"):
		_upsert_notification(
			{
				"name": "Automystics Timesheet Pending Approval",
				"subject": "Timesheet pending: {{ doc.name }}",
				"event": "Value Change",
				"document_type": "Timesheet",
				"value_changed": "workflow_state",
				"message": "<p>Timesheet <strong>{{ doc.name }}</strong> awaits approval.</p>",
				"condition": 'doc.workflow_state == "Pending Approval"',
				"recipients": [{"receiver_by_role": "Projects Manager"}],
			}
		)
