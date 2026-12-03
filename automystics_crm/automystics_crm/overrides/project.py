# Copyright (c) 2026, Automystics Pvt Ltd and contributors
# License: GPL-3.0

"""Project conversion guards — one active Project per Sales Order / Opportunity."""

from __future__ import annotations

import frappe
from frappe import _


ACTIVE_STATUSES = {"Open", "Completed", "On hold"}  # Completed still "owns" the SO link


def validate(doc, method: str | None = None) -> None:
	if getattr(frappe.flags, "in_install", False) or getattr(frappe.flags, "in_migrate", False):
		return
	if getattr(frappe.flags, "ignore_project_conversion_guard", False):
		return
	_guard_duplicate_sales_order(doc)
	_guard_duplicate_opportunity(doc)


def _guard_duplicate_sales_order(doc) -> None:
	if not doc.sales_order:
		return
	if doc.status == "Cancelled":
		return
	filters = {
		"sales_order": doc.sales_order,
		"name": ["!=", doc.name or ""],
		"status": ["!=", "Cancelled"],
	}
	existing = frappe.get_all("Project", filters=filters, pluck="name", limit_page_length=5)
	if existing:
		frappe.throw(
			_(
				"Sales Order {0} already has Project {1}. "
				"Do not create a second Project from the same order."
			).format(doc.sales_order, ", ".join(existing)),
			title=_("Duplicate Project"),
		)


def _guard_duplicate_opportunity(doc) -> None:
	if not doc.meta.has_field("custom_opportunity"):
		return
	opp = doc.get("custom_opportunity")
	if not opp:
		return
	if doc.status == "Cancelled":
		return
	existing = frappe.get_all(
		"Project",
		filters={
			"custom_opportunity": opp,
			"name": ["!=", doc.name or ""],
			"status": ["!=", "Cancelled"],
		},
		pluck="name",
		limit_page_length=5,
	)
	if existing:
		frappe.throw(
			_(
				"Opportunity {0} already has Project {1}. "
				"Link the existing Project or cancel it before creating another."
			).format(opp, ", ".join(existing)),
			title=_("Duplicate Project"),
		)
