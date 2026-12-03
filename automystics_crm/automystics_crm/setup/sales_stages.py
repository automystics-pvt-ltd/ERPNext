# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Seed enterprise Sales Stage masters for Opportunity.sales_stage (idempotent)."""

from __future__ import annotations

import frappe

from automystics_crm.constants import DEFAULT_SALES_STAGES

# Re-export for callers/tests.
__all__ = ["DEFAULT_SALES_STAGES", "ensure_sales_stages"]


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
