# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Seed enterprise Sales Stage / Opportunity Type masters (idempotent)."""

from __future__ import annotations

import frappe

from automystics_crm.constants import DEFAULT_SALES_STAGES

DEFAULT_OPPORTUNITY_TYPES = ["Sales", "Maintenance", "Services"]

# Re-export for callers/tests.
__all__ = [
	"DEFAULT_OPPORTUNITY_TYPES",
	"DEFAULT_SALES_STAGES",
	"ensure_opportunity_types",
	"ensure_sales_stages",
]


def ensure_sales_stages() -> list[str]:
	"""Create missing Sales Stage rows; return names created this run."""
	if not frappe.db.exists("DocType", "Sales Stage"):
		return []
	created: list[str] = []
	for stage_name in DEFAULT_SALES_STAGES:
		if frappe.db.exists("Sales Stage", stage_name):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Sales Stage",
				"stage_name": stage_name,
			}
		)
		doc.insert(ignore_permissions=True)
		created.append(stage_name)
	return created


def ensure_opportunity_types() -> list[str]:
	"""Create missing Opportunity Type rows used by Opportunity.opportunity_type."""
	if not frappe.db.exists("DocType", "Opportunity Type"):
		return []
	created: list[str] = []
	for type_name in DEFAULT_OPPORTUNITY_TYPES:
		if frappe.db.exists("Opportunity Type", type_name):
			continue
		frappe.get_doc({"doctype": "Opportunity Type", "name": type_name}).insert(
			ignore_permissions=True
		)
		created.append(type_name)
	return created
